"""聚合阶段：privy 多分片还原 + local-first 本地还原。"""

from __future__ import annotations

import time
from typing import Any

from privy import aggregate as privy_aggregate
from privy.vault import Vault

from ..core import Confidence, StageLog, now_iso
from localfirst.core import CloudResult, LocalResult
from localfirst.aggregator import ResultAggregator


class AggregationStage:
    """聚合云端多分片回答并做本地还原。"""

    def __init__(self) -> None:
        self._local_aggregator = ResultAggregator()

    def run(
        self,
        cloud_answers: list,
        split_result: Any,
        vault: Vault,
        local_result: Any = None,
    ) -> tuple:
        """聚合回答。

        Returns:
            (final_answer, privy_aggregation_result, stage_log)
        """
        started = now_iso()
        t0 = time.perf_counter()

        privy_result = privy_aggregate(cloud_answers, vault, restore=True)

        # local-first 还原：把云端聚合结果与本地映射合并
        final_answer = privy_result.answer
        if local_result is not None:
            cloud = CloudResult(content=privy_result.answer, raw=privy_result.answer)
            final_answer = self._local_aggregator.aggregate(cloud, local_result)

        elapsed = (time.perf_counter() - t0) * 1000.0
        confidence = Confidence(
            value=float(privy_result.confidence),
            method="privy_aggregation",
            details={
                "n_shards": privy_result.n_shards,
                "decoys": privy_result.decoys,
                "restored": privy_result.restored,
            },
        )
        log = StageLog(
            stage="aggregation.restore",
            started_at=started,
            finished_at=now_iso(),
            duration_ms=round(elapsed, 3),
            confidence=confidence.clamped(),
            inputs={
                "n_answers": len(cloud_answers),
                "vault_size": len(vault),
            },
            outputs={
                "final_answer": final_answer,
                "confidence": privy_result.confidence,
                "restored": privy_result.restored,
            },
            metadata={"privy_audit": privy_result.audit},
        )
        return final_answer, privy_result, log


__all__ = ["AggregationStage"]
