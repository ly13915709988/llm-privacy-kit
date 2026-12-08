"""privy: 单云端隐私分片代理。

目标：不信任服务商的前提下，通过分片+加噪+诱饵+审计，
大幅提高服务商拼凑原文的成本（非数学保证，消费级硬件可用）。

核心流程：
  原始数据 → splitter 分片+加噪 → 多会话分发 → aggregator 聚合 → 还原+置信区间
"""

from .core import Shard, Secret, SplitResult, AggregationResult
from .splitter import split, make_splitter
from .decoy import add_decoys
from .vault import Vault
from .aggregator import aggregate
from .audit import AuditLog, audit_report

__all__ = [
    "Shard",
    "Secret",
    "SplitResult",
    "AggregationResult",
    "split",
    "make_splitter",
    "add_decoys",
    "Vault",
    "aggregate",
    "AuditLog",
    "audit_report",
]

__version__ = "0.1.0"