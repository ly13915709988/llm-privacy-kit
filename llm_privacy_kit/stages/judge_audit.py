"""judgeguard 审计阶段：对 judge 可信度做审计。"""

from __future__ import annotations

import time
from typing import Any, List, Optional

from judgeguard import (
    Candidate,
    Sample,
    build_card,
    make_stub_judge,
)
from judgeguard.core import Judge

from ..core import Confidence, StageLog, now_iso


class JudgeAuditStage:
    """封装 judgeguard 的 judge 可信度审计。"""

    def __init__(
        self,
        judge_name: str = "stub",
        judge: Optional[Judge] = None,
        samples: Optional[List[Sample]] = None,
        consistency_repeats: int = 3,
        pass_threshold: float = 0.7,
    ) -> None:
        self.judge_name = judge_name
        self.judge = judge
        self.samples = samples
        self.consistency_repeats = consistency_repeats
        self.pass_threshold = pass_threshold

    def run(self, final_answer: str = "") -> tuple:
        """运行审计。

        Returns:
            (trust_score, passed, judge_card, stage_log)
        """
        started = now_iso()
        t0 = time.perf_counter()

        judge = self.judge
        if judge is None:
            judge = make_stub_judge(seed=42)

        samples = self.samples
        if not samples:
            samples = [
                Sample(
                    prompt="Audit privacy pipeline output trust",
                    candidates=[Candidate(text=final_answer or "n/a")],
                )
            ]

        card = build_card(
            judge,
            single_samples=samples,
            consistency_repeats=self.consistency_repeats,
            pass_threshold=self.pass_threshold,
        )

        elapsed = (time.perf_counter() - t0) * 1000.0
        trust_score = float(card.trust_score)
        confidence = Confidence(
            value=trust_score,
            method="judge_trust_score",
            details={
                "passed": card.passed,
                "judge_name": card.judge_name,
                "notes": card.notes,
            },
        )
        log = StageLog(
            stage="judge_audit.trust",
            started_at=started,
            finished_at=now_iso(),
            duration_ms=round(elapsed, 3),
            confidence=confidence.clamped(),
            inputs={"n_samples": len(samples)},
            outputs={
                "trust_score": trust_score,
                "passed": card.passed,
                "notes": card.notes,
            },
            metadata={"card": card.to_dict()},
        )
        return trust_score, bool(card.passed), card, log


__all__ = ["JudgeAuditStage"]
