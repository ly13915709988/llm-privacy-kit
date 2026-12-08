"""核心抽象：Judge 与评分结果。

Judge 是"被监理的评委"。它接收一个待评样本（prompt + 一个或两个候选回答），
返回一个 JudgeResult（分数 + 可选理由）。judgeguard 不关心 judge 内部怎么实现，
只通过反复调用它来测量其可信度。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, List, Optional, Sequence


@dataclass
class Candidate:
    """一个待评回答。"""

    text: str
    # 可选：该回答由哪个模型生成，用于自偏好检测
    generator: Optional[str] = None


@dataclass
class Sample:
    """一条评测样本。

    - 单回答打分场景：只填 candidates[0]
    - 成对比较场景：填 candidates[0] 与 candidates[1]
    """

    prompt: str
    candidates: List[Candidate] = field(default_factory=list)
    # 人工金标准（可选）：成对比较时为 0/1（A胜/B胜），单回答时为分数
    human_label: Optional[float] = None
    # 任意元数据（语言、场景标签等）
    meta: dict = field(default_factory=dict)


@dataclass
class JudgeResult:
    """judge 的一次打分结果。

    score: 单回答场景下的分数（任意标度，建议 0-10 或 1-5）
    preference: 成对比较场景下 0 表示 A 胜、1 表示 B 胜、0.5 平局
    raw: judge 原始返回（如理由文本），便于审计
    """

    score: Optional[float] = None
    preference: Optional[float] = None
    raw: Optional[str] = None


# Judge 调用协议：给定样本，返回 JudgeResult
JudgeFn = Callable[[Sample], JudgeResult]


class Judge:
    """对 judge 调用的一层轻封装，便于统一记录与复用。"""

    def __init__(self, fn: JudgeFn, name: str = "judge"):
        self._fn = fn
        self.name = name

    def __call__(self, sample: Sample) -> JudgeResult:
        return self._fn(sample)


def judge_from_callable(fn: JudgeFn, name: str = "judge") -> Judge:
    """从一个函数构造 Judge。"""
    return Judge(fn, name=name)


def make_stub_judge(
    base_score: float = 7.0,
    position_bias: float = 0.0,
    verbosity_bias: float = 0.0,
    self_preference: float = 0.0,
    noise: float = 0.0,
    seed: int = 0,
) -> Judge:
    """构造一个带可控偏差的合成 judge，用于演示与自测。

    仅用于 demo / 单元测试，真实使用时替换为真实 LLM 调用即可。
    """
    import random

    rng = random.Random(seed)

    def _fn(sample: Sample) -> JudgeResult:
        # 单回答打分
        if len(sample.candidates) == 1:
            s = base_score + rng.gauss(0, noise)
            return JudgeResult(score=round(s, 3), raw="stub-single")

        # 成对比较
        a, b = sample.candidates[0], sample.candidates[1]
        # 基础质量差（这里用长度近似"冗长"带来的虚假优势）
        va = base_score + verbosity_bias * (len(a.text) - len(b.text)) / 100.0
        vb = base_score
        # 位置偏差：A 在前则 A 加成
        va += position_bias
        # 自偏好：A 由本 judge 同名模型生成则加成
        if a.generator and a.generator == "self":
            va += self_preference
        va += rng.gauss(0, noise)
        vb += rng.gauss(0, noise)
        if abs(va - vb) < 1e-9:
            pref = 0.5
        else:
            pref = 0.0 if va > vb else 1.0
        return JudgeResult(preference=pref, raw="stub-pair")

    return Judge(_fn, name="stub")


__all__ = [
    "Candidate",
    "Sample",
    "JudgeResult",
    "Judge",
    "JudgeFn",
    "judge_from_callable",
    "make_stub_judge",
]