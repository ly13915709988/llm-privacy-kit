"""本地特征提取器：从敏感数据提取不可识别特征，原文不出本机。"""

from __future__ import annotations

import re
from typing import Callable, List

from .core import Feature, LocalResult


def _extract_numeric_features(text: str) -> List[Feature]:
    """提取数值特征（温度、压力等）。"""
    feats = []
    # 找所有 数字+单位 模式
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(℃|°C|MPa|kPa|bar|mol|%|ppm)", text):
        val = float(m.group(1))
        unit = m.group(2)
        feats.append(Feature(name=f"numeric_{unit}", value=val))
    return feats


def _extract_entity_features(text: str) -> List[Feature]:
    """提取实体特征（物质类别，而非具体名称）。"""
    feats = []
    # 简单关键词匹配（MVP 用规则，生产用本地小模型）
    categories = {
        "酸": "acid",
        "酯": "ester",
        "醇": "alcohol",
        "酮": "ketone",
        "苯": "aromatic",
        "烷": "alkane",
    }
    for kw, cat in categories.items():
        if kw in text:
            feats.append(Feature(name="entity_category", value=cat))
    return feats


def make_extractor() -> Callable[[str], LocalResult]:
    """构造默认特征提取器。"""

    def _extract(text: str) -> LocalResult:
        features = _extract_numeric_features(text) + _extract_entity_features(text)
        # 本地映射：保留原文→特征的对应（不出本机）
        # 仅保留长度等非原文特征；原文永不出本机
        local_map = {"original_length": len(text)}
        return LocalResult(features=features, local_map=local_map)

    return _extract


class LocalExtractor:
    """本地特征提取器封装。"""

    def __init__(self):
        self._extract = make_extractor()

    def extract(self, text: str) -> LocalResult:
        return self._extract(text)