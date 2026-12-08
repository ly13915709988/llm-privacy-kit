"""local-first 核心抽象。"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Feature:
    """从敏感数据提取的不可识别特征。"""

    name: str          # 特征名
    value: Any         # 特征值（数值/类别/向量）
    # 不含任何原文，只含数学特征


@dataclass
class LocalResult:
    """本地提取结果。"""

    features: List[Feature]
    # 本地保留的映射（原文→特征），不出本机
    local_map: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CloudResult:
    """云端返回结果。"""

    content: str
    raw: Optional[str] = None