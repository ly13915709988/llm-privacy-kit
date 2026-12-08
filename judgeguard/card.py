"""judge-card：一份可审计、可发布、可 diff 的 judge 可信度报告。

整合一致性 / 偏差 / 校准三类结果，给出一个总的可信度结论，
并可序列化为 JSON（进 CI、做版本对比、生成 badge）。
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import List, Optional

from .bias import BiasReport, bias_report
from .calibration import CalibrationReport, calibration_report
from .consistency import ConsistencyReport, consistency_report
from .core import Judge, Sample


@dataclass
class JudgeCard:
    judge_name: str
    consistency: Optional[ConsistencyReport] = None
    bias: Optional[BiasReport] = None
    calibration: Optional[CalibrationReport] = None
    # 综合可信度 0-1 与是否通过门禁
    trust_score: float = 0.0
    passed: bool = False
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def build_card(
    judge: Judge,
    single_samples: Optional[List[Sample]] = None,
    pairs: Optional[List[Sample]] = None,
    calib_samples: Optional[List[Sample]] = None,
    consistency_repeats: int = 5,
    pass_threshold: float = 0.7,
) -> JudgeCard:
    """一站式构建 judge-card。

    参数按需提供：只传哪类样本，就只跑哪类检测。
    """
    card = JudgeCard(judge_name=judge.name)
    parts: List[float] = []

    if single_samples:
        card.consistency = consistency_report(judge, single_samples, repeats=consistency_repeats)
        # 稳定性得分：std 越小越高
        stab = max(0.0, 1.0 - card.consistency.mean_std)
        parts.append(stab)
        card.notes.append(
            f"一致性: mean_std={card.consistency.mean_std} ({'稳定' if card.consistency.stable else '漂移过大'})"
        )

    if pairs:
        card.bias = bias_report(judge, pairs)
        # 偏差得分：三类偏差绝对值越小越高
        dev = (
            abs(card.bias.position_bias)
            + abs(card.bias.verbosity_bias)
            + abs(card.bias.self_preference)
        ) / 3.0
        parts.append(max(0.0, 1.0 - dev * 2))
        card.notes.append(
            f"偏差: pos={card.bias.position_bias} verb={card.bias.verbosity_bias} "
            f"self={card.bias.self_preference} flips={card.bias.flips}"
        )

    if calib_samples:
        card.calibration = calibration_report(judge, calib_samples)
        parts.append(card.calibration.reliability)
        card.notes.append(
            f"校准: spearman={card.calibration.spearman} mae={card.calibration.mae} "
            f"reliability={card.calibration.reliability}"
        )

    if parts:
        card.trust_score = round(sum(parts) / len(parts), 4)
    card.passed = card.trust_score >= pass_threshold
    return card


__all__ = ["JudgeCard", "build_card"]