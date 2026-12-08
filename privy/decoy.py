"""诱饵模块：混入假分片，让服务商无法分辨真伪。"""

from __future__ import annotations

import random
import uuid
from typing import List

from .core import Shard


def add_decoys(shards: List[Shard], n_decoys: int = 1) -> List[Shard]:
    """向分片列表中加入诱饵分片。"""
    rng = random.Random()
    decoys: List[Shard] = []
    for i in range(n_decoys):
        decoys.append(Shard(
            shard_id=1000 + i,
            session_id=f"decoy-{uuid.uuid4().hex[:8]}",
            prompt="分析以下数据：\nDUMMY_A=0.0\nDUMMY_B=0.0",
            secrets=[],
            is_decoy=True,
        ))
    return shards + decoys