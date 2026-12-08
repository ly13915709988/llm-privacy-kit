"""一致性检测：同一批样本让 judge 重复评 N 次，测量分数漂移。

回答的问题："这个 judge 稳不稳？" —— 同一输入多次评分波动越小越可信。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .core import Judge, Sample
from .stats import mean, pstdev


@dataclass
class ConsistencyReport:
    repeats: int
    mean_std: float          # 各样本多次评分标准差的均值（越小越稳）
    max_std: float           # 最不稳定的样本标准差
    per_sample_std: List[float]
    stable: bool             # 是否达到稳定阈值


def consistency_report(
    judge: Judge,
    samples: List[Sample],
    repeats: int = 5,
    std_threshold: float = 0.5,
) -> ConsistencyReport:
    """对每条样本重复评分 repeats 次，统计分数标准差。"""
    if repeats < 2:
        raise ValueError("repeats 至少为 2")

    per_sample_std: List[float] = []
    for s in samples:
        scores = []
        for _ in range(repeats):
            r = judge(s)
            if r.score is None:
                raise ValueError("一致性检测要求 judge 返回 score（单回答打分）")
            scores.append(r.score)
        per_sample_std.append(pstdev(scores))

    mean_std = mean(per_sample_std)
    max_std = max(per_sample_std) if per_sample_std else 0.0
    return ConsistencyReport(
        repeats=repeats,
        mean_std=round(mean_std, 4),
        max_std=round(max_std, 4),
        per_sample_std=[round(x, 4) for x in per_sample_std],
        stable=mean_std <= std_threshold,
    )


__all__ = ["ConsistencyReport", "consistency_report"]