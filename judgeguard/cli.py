"""judgeguard 命令行：从 JSON 配置构建 judge-card，并支持 CI 门禁。

用法：
  python -m judgeguard.cli build   --config card.json --out card-out.json
  python -m judgeguard.cli verify  --config card.json --baseline baseline.json

config 文件格式（示例）：
{
  "judge": "stub",                     # 或 "openai"
  "consistency": {"repeats": 3},
  "single": [{"prompt": "q", "candidates": [{"text": "a"}]}],
  "pairs":  [{"prompt": "哪个好?", "candidates": [{"text": "a"}, {"text": "b"}]}],
  "calib":  [{"prompt": "q", "candidates": [{"text": "a"}], "human_label": 7}],
  "pass_threshold": 0.7
}

verify 会对比 baseline 的 trust_score，下降超过容忍值则退出码非 0（CI 失败）。
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import List

from .bias import bias_report  # noqa: F401 (保留导出)
from .card import build_card
from .core import Candidate, Sample, make_stub_judge
from .report import render_json, render_text


def _to_samples(raw: List[dict]) -> List[Sample]:
    samples: List[Sample] = []
    for item in raw:
        cands = [Candidate(text=c["text"], generator=c.get("generator")) for c in item.get("candidates", [])]
        samples.append(
            Sample(
                prompt=item.get("prompt", ""),
                candidates=cands,
                human_label=item.get("human_label"),
                meta=item.get("meta", {}),
            )
        )
    return samples


def _make_judge(kind: str):
    if kind == "openai":
        from .openai_judge import make_openai_judge

        return make_openai_judge()
    # 默认合成 judge，便于 CI 无 key 也能演示
    return make_stub_judge(position_bias=0.5, noise=0.3, seed=7)


def _load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def cmd_build(args: argparse.Namespace) -> int:
    cfg = _load_config(args.config)
    judge = _make_judge(cfg.get("judge", "stub"))
    card = build_card(
        judge,
        single_samples=_to_samples(cfg.get("single", [])) or None,
        pairs=_to_samples(cfg.get("pairs", [])) or None,
        calib_samples=_to_samples(cfg.get("calib", [])) or None,
        consistency_repeats=cfg.get("consistency", {}).get("repeats", 3),
        pass_threshold=cfg.get("pass_threshold", 0.7),
    )
    out = render_json(card)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out)
    print(render_text(card))
    # build 模式：门禁失败也返回非 0，便于直接当 CI 步骤
    return 0 if card.passed else 2


def cmd_verify(args: argparse.Namespace) -> int:
    cfg = _load_config(args.config)
    judge = _make_judge(cfg.get("judge", "stub"))
    card = build_card(
        judge,
        single_samples=_to_samples(cfg.get("single", [])) or None,
        pairs=_to_samples(cfg.get("pairs", [])) or None,
        calib_samples=_to_samples(cfg.get("calib", [])) or None,
        consistency_repeats=cfg.get("consistency", {}).get("repeats", 3),
        pass_threshold=cfg.get("pass_threshold", 0.7),
    )
    with open(args.baseline, "r", encoding="utf-8") as f:
        baseline = json.load(f)
    base_score = baseline.get("trust_score", 0.0)
    drop = base_score - card.trust_score
    tol = args.tolerance
    print(render_text(card))
    print(f"\nbaseline trust_score={base_score}  current={card.trust_score}  drop={drop:.4f} (tol={tol})")
    if drop > tol:
        print("RESULT: FAIL (可信度下降超过容忍值)")
        return 1
    if not card.passed:
        print("RESULT: FAIL (未过门禁阈值)")
        return 2
    print("RESULT: PASS")
    return 0


def cmd_badge(args: argparse.Namespace) -> int:
    from .badge import render_endpoint_json, render_svg

    with open(args.card, "r", encoding="utf-8") as f:
        card_json = json.load(f)
    # 构造一个轻量对象供 badge 使用
    from .card import JudgeCard

    card = JudgeCard(
        judge_name=card_json.get("judge_name", "judge"),
        trust_score=card_json.get("trust_score", 0.0),
        passed=card_json.get("passed", False),
    )
    if args.svg:
        with open(args.svg, "w", encoding="utf-8") as f:
            f.write(render_svg(card))
        print(f"SVG badge -> {args.svg}")
    if args.endpoint:
        with open(args.endpoint, "w", encoding="utf-8") as f:
            f.write(render_endpoint_json(card))
        print(f"endpoint badge -> {args.endpoint}")
    return 0


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="judgeguard", description="LLM judge 可信度门禁")
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="构建 judge-card")
    p_build.add_argument("--config", required=True)
    p_build.add_argument("--out", default=None)
    p_build.set_defaults(func=cmd_build)

    p_verify = sub.add_parser("verify", help="对比 baseline 做门禁")
    p_verify.add_argument("--config", required=True)
    p_verify.add_argument("--baseline", required=True)
    p_verify.add_argument("--tolerance", type=float, default=0.05)
    p_verify.set_defaults(func=cmd_verify)

    p_badge = sub.add_parser("badge", help="从 judge-card 生成徽章")
    p_badge.add_argument("--card", required=True, help="judge-card JSON 路径")
    p_badge.add_argument("--svg", default=None, help="输出 SVG 路径")
    p_badge.add_argument("--endpoint", default=None, help="输出 shields endpoint JSON 路径")
    p_badge.set_defaults(func=cmd_badge)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())