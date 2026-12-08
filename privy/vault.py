"""本地 vault：替身↔原文映射，仅存本地内存，进程结束即销毁。"""

from __future__ import annotations

from typing import Dict, Optional


class Vault:
    """加密映射表（MVP 用内存 dict，生产应加密落盘）。"""

    def __init__(self, mapping: Optional[Dict[str, str]] = None):
        self._map: Dict[str, str] = dict(mapping or {})

    def put(self, alias: str, original: str) -> None:
        self._map[alias] = original

    def get(self, alias: str) -> Optional[str]:
        return self._map.get(alias)

    def restore(self, text: str) -> str:
        """把文本中的替身还原为原文。"""
        for alias, original in self._map.items():
            text = text.replace(alias, original)
        return text

    def __len__(self) -> int:
        return len(self._map)