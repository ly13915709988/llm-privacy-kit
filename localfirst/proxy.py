"""特征代理：只把特征发给云端，原文不出本机。"""

from __future__ import annotations

from typing import Callable

from .core import CloudResult, LocalResult


def _default_cloud_fn(prompt: str) -> str:
    """默认云端函数（MVP 用 stub，生产替换为真实 LLM 调用）。"""
    return f"[cloud stub] 收到特征: {prompt}"


class FeatureProxy:
    """特征代理：本地特征 → 云端 → 结果。"""

    def __init__(self, cloud_fn: Callable[[str], str] = None):
        self._cloud = cloud_fn or _default_cloud_fn

    def send(self, local: LocalResult) -> CloudResult:
        # 只发特征，不发原文
        feature_str = ", ".join(f"{f.name}={f.value}" for f in local.features)
        prompt = f"基于以下特征进行分析: {feature_str}"
        raw = self._cloud(prompt)
        return CloudResult(content=raw, raw=raw)