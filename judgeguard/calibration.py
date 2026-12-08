"""人工对齐校准：judge 的打分和人工金标准对不对得上。

回答的问题："judge 说 8 分，到底可不可信？" —— 用一批人工标注样本，
计算 judge 分与人工分的 Spearman 相关、平均绝对误差，给出可信度分。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .core import Judge, Sample
from .stats import mean, spearman


@dataclass
class CalibrationReport:
    n: int
    spearman: float      # judge 分 vs 人工分 秩相关，越接近 1 越好
    mae: float           # 平均绝对误差（需 judge 与人工同标度）
    reliability: float   # 综合可信度 0-1
    reliable: bool


def calibration_report(
    judge: Judge,
    samples: List[Sample],
    mae_threshold: float = 1.0,
    rho_threshold: float = 0.7,
) -> CalibrationReport:
    """用带 human_label 的样本做校准。

    要求：每个样本有 human_label，且 judge 返回 score（同标度）。
    """
    judge_scores: List[float] = []
    human_scores: List[float] = []

    for s in samples:
        if s.human_label is None:
            raise ValueError("校准要求每个样本提供 human_label")
        r = judge(s)
        if r.score is None:
            raise ValueError("校准要求 judge 返回 score")
        judge_scores.append(r.score)
        human_scores.append(s.human_label)

    n = len(judge_scores)
    if n < 2:
        raise ValueError("校准至少需要 2 个样本")

    rho = spearman(judge_scores, human_scores)
    mae = mean([abs(j - h) for j, h in zip(judge_scores, human_scores)])

    # 综合可信度：相关与误差各占一半，映射到 0-1
    rho_part = max(0.0, min(1.0, (rho + 1) / 2))      # [-1,1] -> [0,1]
    mae_part = max(0.0, 1.0 - mae / (mae_threshold * 2))
    reliability = round(0.5 * rho_part + 0.5 * mae_part, 4)

    return CalibrationReport(
        n=n,
        spearman=round(rho, 4),
        mae=round(mae, 4),
        reliability=reliability,
        reliable=(rho >= rho_threshold and mae <= mae_threshold),
    )


__all__ = ["CalibrationReport", "calibration_report"]