"""聚合器：合并多分片的云端返回，还原替身，输出置信区间。"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from .core import AggregationResult
from .vault import Vault


def aggregate(
    shard_answers: List[str],
    vault: Vault,
    restore: bool = True,
) -> AggregationResult:
    """聚合多分片回答。

    MVP 策略：拼接回答 + 还原替身 + 置信度 = 1 / (1 + variance)
    """
    if not shard_answers:
        return AggregationResult(answer="", confidence=0.0, n_shards=0, decoys=0, restored=False)

    # 还原替身
    restored_answers = [vault.restore(a) if restore else a for a in shard_answers]
    combined = "\n---\n".join(restored_answers)

    # 置信度：分片越多越稳（简单启发式）
    n = len(shard_answers)
    confidence = min(1.0, 0.5 + 0.1 * n)

    return AggregationResult(
        answer=combined,
        confidence=round(confidence, 4),
        n_shards=n,
        decoys=0,
        restored=restore,
        audit={"n_raw": len(shard_answers)},
    )