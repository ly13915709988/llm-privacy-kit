"""报告渲染：把 JudgeCard 渲染成人类可读文本或 JSON。"""

from __future__ import annotations

import json

from .card import JudgeCard


def render_text(card: JudgeCard) -> str:
    lines = []
    lines.append("=" * 56)
    lines.append(f" judge-card : {card.judge_name}")
    lines.append("=" * 56)
    if card.consistency:
        c = card.consistency
        lines.append(f" [一致性] repeats={c.repeats} mean_std={c.mean_std} "
                     f"max_std={c.max_std} -> {'稳定' if c.stable else '漂移过大'}")
    if card.bias:
        b = card.bias
        lines.append(f" [偏差]   pairs={b.n_pairs} position={b.position_bias:+.3f} "
                     f"verbosity={b.verbosity_bias:+.3f} self={b.self_preference:+.3f} "
                     f"flips={b.flips}")
    if card.calibration:
        cal = card.calibration
        lines.append(f" [校准]   n={cal.n} spearman={cal.spearman} mae={cal.mae} "
                     f"reliability={cal.reliability} -> {'可信' if cal.reliable else '不可信'}")
    lines.append("-" * 56)
    lines.append(f" 综合可信度 trust_score = {card.trust_score}")
    lines.append(f" 门禁结果     -> {'PASS' if card.passed else 'FAIL'}")
    for n in card.notes:
        lines.append(f"   - {n}")
    lines.append("=" * 56)
    return "\n".join(lines)


def render_json(card: JudgeCard) -> str:
    return json.dumps(card.to_dict(), ensure_ascii=False, indent=2)


__all__ = ["render_text", "render_json"]