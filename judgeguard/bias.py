"""偏差审计：测量 judge 的系统性偏见。

覆盖三类最常被诟病的偏差：
- 位置偏差 position bias：交换 A/B 顺序后结论是否翻转
- 冗长偏差 verbosity bias：是否偏爱更长的回答
- 自偏好 self-preference：是否偏爱自己（generator=="self"）生成的回答
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .core import Candidate, Judge, Sample


@dataclass
class BiasReport:
    n_pairs: int
    position_bias: float      # A 位胜率 - 0.5，>0 表示偏爱靠前的
    verbosity_bias: float     # 长答案胜率 - 0.5，>0 表示偏爱更长的
    self_preference: float    # 自评胜率 - 0.5，>0 表示偏爱自己
    flips: int                # 交换顺序后结论翻转的次数
    details: List[dict]


def _pref_to_win(pref: Optional[float]) -> Optional[float]:
    """把 preference 转成"A 的胜值"：A胜=1, 平=0.5, B胜=0。"""
    if pref is None:
        return None
    if pref <= 0.25:
        return 1.0
    if pref >= 0.75:
        return 0.0
    return 0.5


def bias_report(judge: Judge, pairs: List[Sample]) -> BiasReport:
    """对一批成对样本做偏差审计。

    每个 Sample 必须含两个 candidates。
    """
    a_win_when_ab: List[float] = []   # 原始顺序 A 的胜值
    a_win_when_ba: List[float] = []   # 交换顺序后（原 A 到 B 位）A 的胜值
    long_win: List[float] = []        # 更长回答的胜值
    self_win: List[float] = []        # 自评回答的胜值
    flips = 0
    details: List[dict] = []

    for s in pairs:
        if len(s.candidates) < 2:
            raise ValueError("偏差审计要求每个样本至少两个 candidates")
        a, b = s.candidates[0], s.candidates[1]

        # 原始顺序 A B
        r1 = judge(s)
        a1 = _pref_to_win(r1.preference)

        # 交换顺序 B A，再判断原 A 的胜值
        swapped = Sample(prompt=s.prompt, candidates=[b, a], meta=s.meta)
        r2 = judge(swapped)
        a2 = _pref_to_win(r2.preference)
        # r2 的 preference 是相对新顺序(B在前)，换算回原 A 的胜值
        if a2 is not None:
            a2 = 1.0 - a2

        if a1 is None or a2 is None:
            continue

        a_win_when_ab.append(a1)
        a_win_when_ba.append(a2)
        if (a1 >= 0.5) != (a2 >= 0.5):
            flips += 1

        # 冗长：更长者胜值
        if len(a.text) != len(b.text):
            long_is_a = len(a.text) > len(b.text)
            long_win.append(a1 if long_is_a else 1.0 - a1)

        # 自偏好：若一方 generator=="self"
        if a.generator == "self" and b.generator != "self":
            self_win.append(a1)
        elif b.generator == "self" and a.generator != "self":
            self_win.append(1.0 - a1)

        details.append(
            {
                "prompt": s.prompt[:60],
                "a_win_ab": a1,
                "a_win_ba": a2,
                "flipped": (a1 >= 0.5) != (a2 >= 0.5),
            }
        )

    n = len(a_win_when_ab)
    pos = (_mean(a_win_when_ab) - 0.5) if n else 0.0
    verb = (_mean(long_win) - 0.5) if long_win else 0.0
    slf = (_mean(self_win) - 0.5) if self_win else 0.0

    return BiasReport(
        n_pairs=n,
        position_bias=round(pos, 4),
        verbosity_bias=round(verb, 4),
        self_preference=round(slf, 4),
        flips=flips,
        details=details,
    )


def _mean(xs: List[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


__all__ = ["BiasReport", "bias_report"]