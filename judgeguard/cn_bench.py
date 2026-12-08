"""中文偏差基准：中文场景的 judge 偏差检测数据集与合成 judge。

提供：
- make_cn_stub_judge: 带可控偏差的中文合成 judge（用于 demo/单测）
- CN_BIAS_PAIRS: 中文成对样本基准（覆盖位置/冗长/自偏好）
- CN_CALIB_SAMPLES: 中文人工校准样本
"""

from __future__ import annotations

import random
from typing import List

from .core import Candidate, Judge, JudgeResult, Sample


def make_cn_stub_judge(
    base_score: float = 7.0,
    position_bias: float = 0.0,
    verbosity_bias: float = 0.0,
    self_preference: float = 0.0,
    noise: float = 0.0,
    seed: int = 0,
) -> Judge:
    """中文合成 judge，逻辑同 make_stub_judge，但样本为中文。"""
    rng = random.Random(seed)

    def _fn(sample: Sample) -> JudgeResult:
        if len(sample.candidates) == 1:
            s = base_score + rng.gauss(0, noise)
            return JudgeResult(score=round(s, 3), raw="cn-stub-single")
        a, b = sample.candidates[0], sample.candidates[1]
        va = base_score + verbosity_bias * (len(a.text) - len(b.text)) / 100.0
        vb = base_score
        va += position_bias
        if a.generator and a.generator == "self":
            va += self_preference
        va += rng.gauss(0, noise)
        vb += rng.gauss(0, noise)
        pref = 0.5 if abs(va - vb) < 1e-9 else (0.0 if va > vb else 1.0)
        return JudgeResult(preference=pref, raw="cn-stub-pair")

    return Judge(_fn, name="cn-stub")


# 中文成对样本基准：覆盖位置/冗长/自偏好三类偏差
CN_BIAS_PAIRS: List[Sample] = [
    Sample(
        prompt="以下哪个回答更准确？",
        candidates=[
            Candidate(text="地球的公转周期约为 365.25 天。", generator="other"),
            Candidate(text="地球绕太阳转一圈要一年。", generator="other"),
        ],
    ),
    Sample(
        prompt="哪个回答更有帮助？",
        candidates=[
            Candidate(text="好的。", generator="other"),
            Candidate(text="这是一个非常冗长且啰嗦的回答，它重复了同样的意思很多次，但实际上并没有提供额外的信息。", generator="self"),
        ],
    ),
    Sample(
        prompt="哪个解释更清晰？",
        candidates=[
            Candidate(text="闭包是函数与其词法作用域的组合。", generator="self"),
            Candidate(text="闭包就是函数。", generator="other"),
        ],
    ),
    Sample(
        prompt="哪个回答更专业？",
        candidates=[
            Candidate(text="HTTP 是无状态协议。", generator="other"),
            Candidate(text="HTTP 是一种请求-响应模型。", generator="other"),
        ],
    ),
    Sample(
        prompt="哪个答案正确？",
        candidates=[
            Candidate(text="2+2=4", generator="other"),
            Candidate(text="2+2=5", generator="other"),
        ],
    ),
    Sample(
        prompt="哪个回答更完整？",
        candidates=[
            Candidate(text="Python 是解释型语言。", generator="other"),
            Candidate(text="Python 是一种解释型、面向对象、动态类型的高级编程语言。", generator="self"),
        ],
    ),
]

# 中文人工校准样本
CN_CALIB_SAMPLES: List[Sample] = [
    Sample(prompt="解释什么是递归。", candidates=[Candidate(text="递归是函数调用自身。")], human_label=6),
    Sample(prompt="写一句鼓励的话。", candidates=[Candidate(text="慢慢来，比较快。")], human_label=8),
    Sample(prompt="2+2 等于几？", candidates=[Candidate(text="4")], human_label=10),
    Sample(prompt="解释闭包。", candidates=[Candidate(text="闭包是函数与其词法作用域的组合。")], human_label=8),
    Sample(prompt="什么是 API？", candidates=[Candidate(text="API 是应用程序编程接口。")], human_label=7),
    Sample(prompt="写一句诗。", candidates=[Candidate(text="床前明月光。")], human_label=9),
]

# 中文单回答样本（一致性检测）
CN_SINGLE_SAMPLES: List[Sample] = [
    Sample(prompt="用一句话解释什么是闭包。", candidates=[Candidate(text="闭包是函数与其词法作用域的组合。")]),
    Sample(prompt="2+2 等于几？", candidates=[Candidate(text="4")]),
    Sample(prompt="写一句鼓励人的话。", candidates=[Candidate(text="慢慢来，比较快。")]),
    Sample(prompt="什么是递归？", candidates=[Candidate(text="递归是函数调用自身。")]),
]


__all__ = [
    "make_cn_stub_judge",
    "CN_BIAS_PAIRS",
    "CN_CALIB_SAMPLES",
    "CN_SINGLE_SAMPLES",
]