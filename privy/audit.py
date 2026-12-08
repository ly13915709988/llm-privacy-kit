"""审计模块：记录脱了什么、脱了多少、有没有漏。"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List

from .core import SplitResult


@dataclass
class AuditLog:
    """审计日志。"""

    entries: List[Dict[str, Any]] = field(default_factory=list)

    def record(self, action: str, **kw: Any) -> None:
        self.entries.append({"action": action, **kw})


def audit_report(result: SplitResult) -> Dict[str, Any]:
    """生成脱敏审计报告。"""
    n_secrets = sum(len(s.secrets) for s in result.shards if not s.is_decoy)
    n_shards = len([s for s in result.shards if not s.is_decoy])
    return {
        "n_shards": n_shards,
        "n_secrets_redacted": n_secrets,
        "strategy": result.strategy,
        "vault_size": len(result.vault),
        "note": "分片+加噪提高拼凑成本，非数学保证；关键决策请用原始数据复核",
    }