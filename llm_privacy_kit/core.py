"""llm-privacy-kit 核心数据结构。"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class Confidence:
    """单步置信度。"""

    value: float          # 0-1
    method: str = ""      # 计算方法描述
    details: Dict[str, Any] = field(default_factory=dict)

    def clamped(self) -> "Confidence":
        v = max(0.0, min(1.0, float(self.value)))
        return Confidence(value=round(v, 4), method=self.method, details=self.details)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class StageLog:
    """结构化阶段日志。"""

    stage: str
    started_at: str
    finished_at: str
    duration_ms: float
    confidence: Confidence
    inputs: Dict[str, Any] = field(default_factory=dict)
    outputs: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["confidence"] = self.confidence.to_dict()
        return d


@dataclass
class PipelineConfig:
    """管道配置。"""

    noise_ratio: float = 0.05
    n_decoys: int = 1
    cloud_mode: str = "stub"          # stub | openai
    judge_name: str = "stub"
    consistency_repeats: int = 3
    pass_threshold: float = 0.7
    verbose: bool = False
    use_rich: bool = False
    extra: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineResult:
    """管道最终结果。"""

    input_text: str
    final_answer: str
    confidence: float
    logs: List[StageLog] = field(default_factory=list)
    features: List[Dict[str, Any]] = field(default_factory=list)
    shards: List[Dict[str, Any]] = field(default_factory=list)
    cloud_answers: List[str] = field(default_factory=list)
    restored: bool = True
    judge_trust_score: Optional[float] = None
    judge_passed: Optional[bool] = None
    audit_report: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "input_text": self.input_text,
            "final_answer": self.final_answer,
            "confidence": self.confidence,
            "logs": [l.to_dict() for l in self.logs],
            "features": self.features,
            "shards": self.shards,
            "cloud_answers": self.cloud_answers,
            "restored": self.restored,
            "judge_trust_score": self.judge_trust_score,
            "judge_passed": self.judge_passed,
            "audit_report": self.audit_report,
            "metadata": self.metadata,
        }


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
