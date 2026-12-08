"""评估→优化闭环：评估完自动调路由/prompt/模型。

核心思路：
- 评估 judge-card 后，根据可信度短板给出优化建议
- 支持自动路由：根据任务难度选模型
- 支持 prompt 修正建议：针对偏差类型给出修正策略
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .card import JudgeCard


@dataclass
class OptimizationAction:
    """一条优化建议。"""

    target: str          # 优化对象：router / prompt / model
    reason: str          # 原因
    action: str          # 具体动作


@dataclass
class OptimizationPlan:
    """优化方案。"""

    actions: List[OptimizationAction]
    expected_trust_gain: float  # 预期可信度提升


def suggest_optimizations(card: JudgeCard) -> OptimizationPlan:
    """根据 judge-card 短板给出优化建议。"""
    actions: List[OptimizationAction] = []

    if card.consistency and not card.consistency.stable:
        actions.append(OptimizationAction(
            target="model",
            reason=f"一致性差 (mean_std={card.consistency.mean_std})",
            action="换用更稳定的模型，或降低 temperature",
        ))

    if card.bias:
        b = card.bias
        if abs(b.position_bias) > 0.2:
            actions.append(OptimizationAction(
                target="prompt",
                reason=f"位置偏差 {b.position_bias:+.2f}",
                action="在 prompt 中加'忽略顺序，独立评估'，或随机化 A/B 顺序后取平均",
            ))
        if abs(b.verbosity_bias) > 0.2:
            actions.append(OptimizationAction(
                target="prompt",
                reason=f"冗长偏差 {b.verbosity_bias:+.2f}",
                action="在 prompt 中加'不因长度加分，只看质量'",
            ))
        if abs(b.self_preference) > 0.2:
            actions.append(OptimizationAction(
                target="router",
                reason=f"自偏好 {b.self_preference:+.2f}",
                action="用不同模型家族做 judge，避免自评",
            ))

    if card.calibration and not card.calibration.reliable:
        actions.append(OptimizationAction(
            target="prompt",
            reason=f"校准差 (spearman={card.calibration.spearman}, mae={card.calibration.mae})",
            action="增加 few-shot 示例对齐人工标准，或换 judge 模型",
        ))

    # 预期提升：每个 action 约 0.1
    expected = min(0.5, len(actions) * 0.1)
    return OptimizationPlan(actions=actions, expected_trust_gain=round(expected, 4))


# 自动路由：根据任务难度选模型
ROUTER_RULES = [
    # (难度阈值, 推荐模型)
    (0.3, "gpt-4o-mini"),   # 简单任务用便宜模型
    (0.6, "gpt-4o"),        # 中等任务
    (1.0, "gpt-4o"),        # 难任务用最强模型
]


def route_model(task_difficulty: float) -> str:
    """根据任务难度（0-1）自动选模型。"""
    for threshold, model in ROUTER_RULES:
        if task_difficulty <= threshold:
            return model
    return ROUTER_RULES[-1][1]


__all__ = [
    "OptimizationAction",
    "OptimizationPlan",
    "suggest_optimizations",
    "route_model",
]