"""llm-privacy-kit: 隐私保护 LLM 调用链集成工具。

串联 local-first（本地特征提取）+ privy（单云端隐私分片代理）+
judgeguard（LLM-as-a-Judge 可信度审计），提供统一 CLI 与结构化日志。

Pipeline:
    sensitive input
      -> local-first 特征提取
      -> privy 分片 + 加噪
      -> 云端 LLM 调用（每分片）
      -> 本地聚合还原
      -> judgeguard 审计 judge 可信度
"""

from .core import (
    Confidence,
    StageLog,
    PipelineResult,
    PipelineConfig,
)
from .pipeline import PrivacyPipeline, run_pipeline
from .cloud import CloudCaller, make_cloud_caller
from .logging_utils import configure_logging

__all__ = [
    "Confidence",
    "StageLog",
    "PipelineResult",
    "PipelineConfig",
    "PrivacyPipeline",
    "run_pipeline",
    "CloudCaller",
    "make_cloud_caller",
    "configure_logging",
]

__version__ = "0.1.0"
