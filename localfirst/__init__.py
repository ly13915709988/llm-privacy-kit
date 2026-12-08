"""local-first: 本地特征提取 + 云端推理 + 本地还原。

目标：敏感数据永不出本机，云端只收到数学特征，返回后本地还原。
"""

from .core import Feature, LocalResult, CloudResult
from .extractor import LocalExtractor, make_extractor
from .proxy import FeatureProxy
from .aggregator import ResultAggregator

__all__ = [
    "Feature",
    "LocalResult",
    "CloudResult",
    "LocalExtractor",
    "make_extractor",
    "FeatureProxy",
    "ResultAggregator",
]

__version__ = "0.1.0"