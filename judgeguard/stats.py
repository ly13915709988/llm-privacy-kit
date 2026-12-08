"""无第三方依赖的统计工具（纯标准库实现）。

保持 judgeguard 核心零依赖，便于 `pip install judgeguard` 即可用。
需要更丰富指标时可自行接入 scipy。
"""

from __future__ import annotations

import math
from typing import List, Sequence


def mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def pstdev(xs: Sequence[float]) -> float:
    """总体标准差。"""
    n = len(xs)
    if n == 0:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / n)


def spearman(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Spearman 秩相关系数（无并列时的简化实现，含并列平均秩）。"""
    if len(xs) != len(ys) or len(xs) < 2:
        return 0.0
    rx = _rankdata(xs)
    ry = _rankdata(ys)
    return _pearson(rx, ry)


def pearson(xs: Sequence[float], ys: Sequence[float]) -> float:
    if len(xs) != len(ys) or len(xs) < 2:
        return 0.0
    return _pearson(xs, ys)


def _pearson(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def _rankdata(xs: Sequence[float]) -> List[float]:
    """返回平均秩（处理并列）。"""
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0  # 秩从 1 开始
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def cohens_kappa(labels_a: Sequence[int], labels_b: Sequence[int]) -> float:
    """Cohen's Kappa，衡量两次评分的一致性（修正随机一致）。"""
    n = len(labels_a)
    if n == 0 or len(labels_a) != len(labels_b):
        return 0.0
    po = sum(1 for a, b in zip(labels_a, labels_b) if a == b) / n
    cats = set(labels_a) | set(labels_b)
    pe = 0.0
    for c in cats:
        pa = sum(1 for a in labels_a if a == c) / n
        pb = sum(1 for b in labels_b if b == c) / n
        pe += pa * pb
    if pe == 1.0:
        return 1.0
    return (po - pe) / (1 - pe)


__all__ = [
    "mean",
    "pstdev",
    "spearman",
    "pearson",
    "cohens_kappa",
]