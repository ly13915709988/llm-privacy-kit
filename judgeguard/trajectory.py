"""多模态轨迹评估：支持长轨迹/多步 Agent 的评估。

核心抽象：
- TrajectoryStep: 轨迹中的一步（含工具调用、中间状态）
- Trajectory: 完整多步轨迹
- trajectory_report: 对轨迹做评估（步数效率、工具调用正确性、状态一致性）
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from .core import Judge, JudgeResult


@dataclass
class TrajectoryStep:
    """轨迹中的一步。"""

    step_id: int
    tool: Optional[str] = None          # 调用的工具名
    args: Optional[dict] = None         # 工具参数
    result: Optional[str] = None        # 工具返回
    thought: Optional[str] = None       # 推理过程
    # 该步是否正确（人工标注，可选）
    correct: Optional[bool] = None


@dataclass
class Trajectory:
    """完整多步轨迹。"""

    task: str
    steps: List[TrajectoryStep] = field(default_factory=list)
    # 人工标注：任务是否最终完成
    success: Optional[bool] = None
    # 最优步数（用于效率评估）
    optimal_steps: Optional[int] = None


@dataclass
class TrajectoryReport:
    """轨迹评估报告。"""

    n_steps: int
    optimal_steps: Optional[int]
    efficiency: float           # 步数效率 = optimal / actual，越接近 1 越好
    tool_errors: int            # 工具调用错误数
    step_correctness: float     # 步骤正确率
    context_degradation: float  # 上下文腐坏指标（后段步骤正确率下降幅度）
    success: Optional[bool]


def trajectory_report(traj: Trajectory) -> TrajectoryReport:
    """对单条轨迹做评估。"""
    n = len(traj.steps)
    if n == 0:
        return TrajectoryReport(0, traj.optimal_steps, 0.0, 0, 0.0, 0.0, traj.success)

    # 步数效率
    if traj.optimal_steps and traj.optimal_steps > 0:
        eff = min(1.0, traj.optimal_steps / n)
    else:
        eff = 1.0

    # 工具错误
    tool_errors = sum(1 for s in traj.steps if s.correct is False)

    # 步骤正确率
    labeled = [s for s in traj.steps if s.correct is not None]
    step_correctness = (
        sum(1 for s in labeled if s.correct) / len(labeled) if labeled else 0.0
    )

    # 上下文腐坏：前半段正确率 - 后半段正确率
    half = n // 2
    first = [s for s in traj.steps[:half] if s.correct is not None]
    second = [s for s in traj.steps[half:] if s.correct is not None]
    first_acc = sum(1 for s in first if s.correct) / len(first) if first else 0.0
    second_acc = sum(1 for s in second if s.correct) / len(second) if second else 0.0
    degradation = max(0.0, first_acc - second_acc)

    return TrajectoryReport(
        n_steps=n,
        optimal_steps=traj.optimal_steps,
        efficiency=round(eff, 4),
        tool_errors=tool_errors,
        step_correctness=round(step_correctness, 4),
        context_degradation=round(degradation, 4),
        success=traj.success,
    )


def batch_trajectory_report(trajectories: List[Trajectory]) -> List[TrajectoryReport]:
    """批量评估多条轨迹。"""
    return [trajectory_report(t) for t in trajectories]


__all__ = [
    "TrajectoryStep",
    "Trajectory",
    "TrajectoryReport",
    "trajectory_report",
    "batch_trajectory_report",
]