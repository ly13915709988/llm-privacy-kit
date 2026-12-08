"""badge 生成：把 judge-card 的可信度变成可展示的徽章。

支持两种输出：
- endpoint JSON：提交到仓库 / 托管，供 shields.io 动态渲染
  https://img.shields.io/endpoint?url=<RAW_GITHUB>/judge-badge.json
- 本地 SVG：直接生成一张 shields 风格徽章，无需外部服务
"""

from __future__ import annotations

import json
from typing import Optional

from .card import JudgeCard


def _color(score: float) -> str:
    if score >= 0.8:
        return "brightgreen"
    if score >= 0.6:
        return "green"
    if score >= 0.4:
        return "yellow"
    return "red"


def badge_endpoint(card: JudgeCard) -> dict:
    """生成 shields.io endpoint 规范 JSON。"""
    score = card.trust_score
    return {
        "schemaVersion": 1,
        "label": "judge-trust",
        "message": f"{score:.2f}",
        "color": _color(score),
    }


def render_endpoint_json(card: JudgeCard) -> str:
    return json.dumps(badge_endpoint(card), ensure_ascii=False, indent=2)


def render_svg(card: JudgeCard, label: str = "judge-trust") -> str:
    """生成本地 SVG 徽章（shields 扁平风格）。"""
    score = card.trust_score
    color = _color(score)
    # shields 颜色映射到十六进制
    hexmap = {
        "brightgreen": "#4c1",
        "green": "#97CA00",
        "yellow": "#dfb317",
        "red": "#e05d44",
    }
    fill = hexmap.get(color, "#555")
    msg = f"{score:.2f}"

    # 粗略计算宽度
    lw = 7 * len(label) + 20
    mw = 7 * len(msg) + 20
    total = lw + mw
    lx = lw
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="20" role="img" aria-label="{label}: {msg}">
  <linearGradient id="s" x2="0" y2="100%">
    <stop offset="0" stop-color="#bbb" stop-opacity=".1"/>
    <stop offset="1" stop-opacity=".1"/>
  </linearGradient>
  <clipPath id="r"><rect width="{total}" height="20" rx="3" fill="#fff"/></clipPath>
  <g clip-path="url(#r)">
    <rect width="{lw}" height="20" fill="#555"/>
    <rect x="{lw}" width="{mw}" height="20" fill="{fill}"/>
    <rect width="{total}" height="20" fill="url(#s)"/>
  </g>
  <g fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11">
    <text x="{lw/2}" y="15" fill="#010101" fill-opacity=".3">{label}</text>
    <text x="{lw/2}" y="14">{label}</text>
    <text x="{lx + mw/2}" y="15" fill="#010101" fill-opacity=".3">{msg}</text>
    <text x="{lx + mw/2}" y="14">{msg}</text>
  </g>
</svg>
"""


__all__ = [
    "badge_endpoint",
    "render_endpoint_json",
    "render_svg",
]