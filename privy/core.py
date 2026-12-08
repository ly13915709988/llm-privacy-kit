"""privy 核心抽象：Shard / Secret / SplitResult / AggregationResult。"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Secret:
    """一个敏感实体（物质名/参数/术语）。"""

    kind: str          # substance / param / term / identity
    value: str         # 原文
    alias: str         # 替身代号


@dataclass
class Shard:
    """一个分片（发给云端的一个请求）。"""

    shard_id: int
    session_id: str    # 会话隔离标识
    prompt: str        # 脱敏后的提示词
    secrets: List[Secret] = field(default_factory=list)  # 本分片涉及的替身
    is_decoy: bool = False  # 是否为诱饵分片


@dataclass
class SplitResult:
    """分片结果。"""

    shards: List[Shard]
    vault: Dict[str, str]   # alias -> 原文 映射（本地保存）
    strategy: str           # 分片策略描述


@dataclass
class AggregationResult:
    """聚合结果。"""

    answer: str
    confidence: float       # 置信度 0-1
    n_shards: int
    decoys: int
    restored: bool          # 是否还原替身
    audit: Dict[str, Any] = field(default_factory=dict)