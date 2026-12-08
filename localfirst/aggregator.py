"""结果聚合器：云端结果 + 本地映射 → 最终还原结果。"""

from __future__ import annotations

from .core import CloudResult, LocalResult


class ResultAggregator:
    """聚合云端结果与本地映射，输出最终结果。"""

    def aggregate(self, cloud: CloudResult, local: LocalResult) -> str:
        # MVP：拼接云端结果 + 本地上下文
        return (
            f"原始数据长度: {local.local_map.get('original_length', 0)}\n"
            f"云端分析: {cloud.content}\n"
            f"本地还原完成（原文未出本机）"
        )