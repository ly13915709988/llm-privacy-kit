"""local-first 阶段：本地特征提取。"""

from __future__ import annotations

import time
from typing import Any, Dict, List

from ..core import Confidence, StageLog, now_iso
from localfirst import LocalExtractor, FeatureProxy, ResultAggregator


class LocalFirstStage:
    """封装 local-first 的特征提取与本地还原。"""

    def __init__(self):
        self.extractor = LocalExtractor()
        self.proxy = FeatureProxy()
        self.aggregator = ResultAggregator()

    def extract(self, text: str) -> tuple:
        """提取特征，返回 (LocalResult, StageLog)。"""
        started = now_iso()
        t0 = time.perf_counter()
        local = self.extractor.extract(text)
        elapsed = (time.perf_counter() - t0) * 1000.0
        features = [{"name": f.name, "value": f.value} for f in local.features]
        # 置信度：特征数量 / max(1, 预期) 的简单启发式
        conf_val = min(1.0, len(features) / 5.0) if features else 0.1
        if not features:
            conf_val = 0.2
        confidence = Confidence(value=conf_val, method="feature_count_heuristic",
                                details={"n_features": len(features)})
        log = StageLog(
            stage="local_first.extract",
            started_at=started,
            finished_at=now_iso(),
            duration_ms=round(elapsed, 3),
            confidence=confidence.clamped(),
            inputs={"text_length": len(text), "raw_preview": text[:60]},
            outputs={"n_features": len(features), "features": features,
                     "local_map": local.local_map},
            metadata={"raw_never_leaves": True},
        )
        return local, log

    def aggregate(self, cloud_content: str, local: Any) -> str:
        cloud = None
        # 构造 CloudResult
        from localfirst.core import CloudResult
        cloud = CloudResult(content=cloud_content, raw=cloud_content)
        return self.aggregator.aggregate(cloud, local)

    def feature_prompt(self, local: Any) -> str:
        return ", ".join(f"{f.name}={f.value}" for f in local.features)


__all__ = ["LocalFirstStage"]
