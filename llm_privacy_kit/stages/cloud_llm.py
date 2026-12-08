"""云端 LLM 调用阶段：对每个分片调用云端。"""

from __future__ import annotations

import time
from typing import Any, Callable, Dict, List

from ..core import Confidence, StageLog, now_iso
from ..cloud import CloudCaller


class CloudLLMStage:
    """对分片列表逐个调用云端 LLM。"""

    def __init__(self, caller: CloudCaller):
        self.caller = caller

    def run(self, shards: List[Any]) -> tuple:
        started = now_iso()
        t0 = time.perf_counter()
        answers: List[str] = []
        errors: List[str] = []
        for s in shards:
            try:
                ans = self.caller.call(s.prompt)
                answers.append(ans)
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))
                answers.append(f"[error] {exc}")
        elapsed = (time.perf_counter() - t0) * 1000.0
        n_ok = len(shards) - len(errors)
        conf_val = (n_ok / len(shards)) if shards else 0.0
        confidence = Confidence(value=conf_val, method="success_rate",
                                details={"n_ok": n_ok, "n_err": len(errors)})
        log = StageLog(
            stage="cloud_llm.call",
            started_at=started,
            finished_at=now_iso(),
            duration_ms=round(elapsed, 3),
            confidence=confidence.clamped(),
            inputs={"n_shards": len(shards), "mode": getattr(self.caller, "mode", "custom")},
            outputs={"n_answers": len(answers), "answers": answers, "errors": errors},
            metadata={},
        )
        return answers, log


__all__ = ["CloudLLMStage"]
