"""judgeguard: 给 LLM-as-a-Judge 打分的"评委监理"。

检验一个 LLM judge 是否可信：一致性、偏差（位置/冗长/自偏好）、
人工对齐校准，并输出可审计的 judge-card 报告，可接入 CI 作为质量门禁。
"""

from .core import (
    Judge,
    JudgeResult,
    Sample,
    Candidate,
    judge_from_callable,
    make_stub_judge,
)
from .consistency import consistency_report
from .bias import bias_report
from .calibration import calibration_report
from .card import JudgeCard, build_card
from .report import render_text, render_json
from .badge import badge_endpoint, render_endpoint_json, render_svg
from .cn_bench import (
    make_cn_stub_judge,
    CN_BIAS_PAIRS,
    CN_CALIB_SAMPLES,
    CN_SINGLE_SAMPLES,
)
from .trajectory import (
    TrajectoryStep,
    Trajectory,
    TrajectoryReport,
    trajectory_report,
    batch_trajectory_report,
)
from .optimize import (
    OptimizationAction,
    OptimizationPlan,
    suggest_optimizations,
    route_model,
)

# 真实 LLM judge 需要 openai 库，按可选依赖处理
try:
    from .openai_judge import make_openai_judge
except Exception:  # noqa: BLE001 - openai 未安装时不影响核心功能
    make_openai_judge = None  # type: ignore[assignment]

__all__ = [
    "Judge",
    "JudgeResult",
    "Sample",
    "Candidate",
    "judge_from_callable",
    "make_stub_judge",
    "consistency_report",
    "bias_report",
    "calibration_report",
    "JudgeCard",
    "build_card",
    "render_text",
    "render_json",
    "badge_endpoint",
    "render_endpoint_json",
    "render_svg",
    "make_cn_stub_judge",
    "CN_BIAS_PAIRS",
    "CN_CALIB_SAMPLES",
    "CN_SINGLE_SAMPLES",
    "TrajectoryStep",
    "Trajectory",
    "TrajectoryReport",
    "trajectory_report",
    "batch_trajectory_report",
    "OptimizationAction",
    "OptimizationPlan",
    "suggest_optimizations",
    "route_model",
]

if make_openai_judge is not None:
    __all__.append("make_openai_judge")

__version__ = "0.1.0"