"""privy 阶段：分片 + 加噪 + 诱饵。"""

from __future__ import annotations

import time
from typing import Any, Dict, List

from ..core import Confidence, StageLog, now_iso
from privy import split, add_decoys, Vault, audit_report, aggregate as privy_aggregate


class PrivyStage:
    """封装 privy 的分片/加噪/诱饵/聚合。"""

    def __init__(self, noise_ratio: float = 0.05, n_decoys: int = 1):
        self.noise_ratio = noise_ratio
        self.n_decoys = n_decoys

    def shard(self, text: str) -> tuple:
        """分片，返回 (SplitResult, StageLog)。"""
        started = now_iso()
        t0 = time.perf_counter()
        result = split(text, noise_ratio=self.noise_ratio)
        shards = add_decoys(result.shards, n_decoys=self.n_decoys)
        # 重新挂到 result? keep separate
        elapsed = (time.perf_counter() - t0) * 1000.0
        n_real = len([s for s in shards if not s.is_decoy])
        conf_val = min(1.0, 0.4 + 0.15 * n_real + (0.1 if self.n_decoys > 0 else 0.0))
        confidence = Confidence(value=conf_val, method="shard_count_heuristic",
                                details={"n_real": n_real, "n_decoys": self.n_decoys})
        shard_dicts = [
            {"shard_id": s.shard_id, "session_id": s.session_id,
             "prompt": s.prompt, "is_decoy": s.is_decoy,
             "n_secrets": len(s.secrets)}
            for s in shards
        ]
        log = StageLog(
            stage="privy.shard",
            started_at=started,
            finished_at=now_iso(),
            duration_ms=round(elapsed, 3),
            confidence=confidence.clamped(),
            inputs={"text_length": len(text), "noise_ratio": self.noise_ratio},
            outputs={"n_shards": len(shards), "n_real": n_real,
                     "n_decoys": self.n_decoys, "shards": shard_dicts,
                     "vault_size": len(result.vault), "strategy": result.strategy},
            metadata={"audit": audit_report(result)},
        )
        # attach vault to result for later; store on log metadata not enough; return result+shards
        result.shards = shards  # include decoys in result.shards for consistency
        return result, shards, log

    def vault(self, split_result: Any) -> Vault:
        return Vault(split_result.vault)

    def audit(self, split_result: Any) -> Dict[str, Any]:
        return audit_report(split_result)

    def aggregate(self, answers: List[str], vault: Vault, restore: bool = True) -> Any:
        return privy_aggregate(answers, vault, restore=restore)


__all__ = ["PrivyStage"]
