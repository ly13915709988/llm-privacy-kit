"""隐私保护 LLM 调用管道：串联 local-first + privy + judgeguard。"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from .core import (
    PipelineConfig,
    PipelineResult,
    Confidence,
    StageLog,
    now_iso,
)
from .cloud import make_cloud_caller, CloudCaller
from .logging_utils import configure_logging, log_stage
from .stages.local_first import LocalFirstStage
from .stages.privy import PrivyStage
from .stages.cloud_llm import CloudLLMStage
from .stages.aggregation import AggregationStage
from .stages.judge_audit import JudgeAuditStage


class PrivacyPipeline:
    """隐私保护 LLM 调用管道。"""

    def __init__(
        self,
        config: Optional[PipelineConfig] = None,
        cloud_caller: Optional[CloudCaller] = None,
        judge: Any = None,
        samples: Optional[List[Any]] = None,
        logger: Any = None,
    ) -> None:
        self.config = config or PipelineConfig()
        self.logger = logger or configure_logging(
            verbose=self.config.verbose, use_rich=self.config.use_rich
        )

        model = self.config.extra.get("cloud_model") or self.config.extra.get("model") or "gpt-4o-mini"
        self.cloud_caller = cloud_caller or make_cloud_caller(
            mode=self.config.cloud_mode, model=model
        )

        self.local_first = LocalFirstStage()
        self.privy = PrivyStage(
            noise_ratio=self.config.noise_ratio,
            n_decoys=self.config.n_decoys,
        )
        self.cloud = CloudLLMStage(self.cloud_caller)
        self.aggregation = AggregationStage()
        self.judge_audit = JudgeAuditStage(
            judge_name=self.config.judge_name,
            judge=judge,
            samples=samples,
            consistency_repeats=self.config.consistency_repeats,
            pass_threshold=self.config.pass_threshold,
        )

    def run(self, text: str) -> PipelineResult:
        """运行完整管道。"""
        logs: List[StageLog] = []

        # 1. local-first 特征提取
        local, log1 = self.local_first.extract(text)
        logs.append(log1)
        log_stage(self.logger, log1, use_rich=self.config.use_rich)
        features = [{"name": f.name, "value": f.value} for f in local.features]

        # 2. privy 分片 + 加噪 (+ 诱饵)
        feature_text = self.local_first.feature_prompt(local)
        if not feature_text.strip():
            feature_text = f"original_length={len(text)}"
        split_result, shards, log2 = self.privy.shard(feature_text)
        logs.append(log2)
        log_stage(self.logger, log2, use_rich=self.config.use_rich)

        # 3. 云端 LLM 调用（每分片）
        answers, log3 = self.cloud.run(shards)
        logs.append(log3)
        log_stage(self.logger, log3, use_rich=self.config.use_rich)

        # 4. 本地聚合还原
        vault = self.privy.vault(split_result)
        final_answer, privy_result, log4 = self.aggregation.run(
            answers, split_result, vault, local
        )
        logs.append(log4)
        log_stage(self.logger, log4, use_rich=self.config.use_rich)

        # 5. judgeguard 信任审计
        trust_score, passed, _card, log5 = self.judge_audit.run(final_answer)
        logs.append(log5)
        log_stage(self.logger, log5, use_rich=self.config.use_rich)

        # 综合置信度：各阶段置信度 + judge 信任分的算术平均
        conf_values = [l.confidence.value for l in logs]
        overall = sum(conf_values) / len(conf_values) if conf_values else 0.0

        shard_dicts = [
            {
                "shard_id": s.shard_id,
                "session_id": s.session_id,
                "prompt": s.prompt,
                "is_decoy": s.is_decoy,
                "n_secrets": len(s.secrets),
            }
            for s in shards
        ]

        audit = self.privy.audit(split_result)

        result = PipelineResult(
            input_text=text,
            final_answer=final_answer,
            confidence=round(float(overall), 4),
            logs=logs,
            features=features,
            shards=shard_dicts,
            cloud_answers=answers,
            restored=True,
            judge_trust_score=trust_score,
            judge_passed=passed,
            audit_report=audit,
            metadata={
                "n_stages": len(logs),
                "noise_ratio": self.config.noise_ratio,
                "n_decoys": self.config.n_decoys,
                "cloud_mode": self.config.cloud_mode,
            },
        )
        return result


def run_pipeline(
    text: str,
    config: Optional[PipelineConfig] = None,
    cloud_caller: Optional[CloudCaller] = None,
    judge: Any = None,
    samples: Optional[List[Any]] = None,
) -> PipelineResult:
    """便捷函数：运行管道。"""
    pipeline = PrivacyPipeline(
        config=config, cloud_caller=cloud_caller, judge=judge, samples=samples
    )
    return pipeline.run(text)


__all__ = ["PrivacyPipeline", "run_pipeline"]
