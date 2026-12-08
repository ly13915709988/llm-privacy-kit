"""llm-privacy-kit 命令行入口。"""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .core import PipelineConfig
from .pipeline import run_pipeline
from .logging_utils import dumps


def _read_input(args: argparse.Namespace) -> str:
    if getattr(args, "input", None):
        return args.input
    if getattr(args, "file", None):
        with open(args.file, "r", encoding="utf-8") as f:
            return f.read()
    # stdin
    if not sys.stdin.isatty():
        data = sys.stdin.read()
        if data.strip():
            return data
    # 默认示例
    return (
        "物质=乙醇, 温度=85℃, 压力=2.5MPa, 浓度=12%, "
        "催化剂=Pt, 产率=95%, 反应时间=3h"
    )


def _build_config(args: argparse.Namespace) -> PipelineConfig:
    extra: dict = {}
    if getattr(args, "model", None):
        extra["cloud_model"] = args.model
    return PipelineConfig(
        noise_ratio=getattr(args, "noise_ratio", 0.05),
        n_decoys=getattr(args, "decoys", 1),
        cloud_mode=getattr(args, "cloud_mode", "stub"),
        verbose=getattr(args, "verbose", False),
        use_rich=getattr(args, "use_rich", False),
        extra=extra,
    )


def cmd_run(args: argparse.Namespace) -> int:
    text = _read_input(args)
    config = _build_config(args)
    result = run_pipeline(text, config=config)
    if getattr(args, "json", False) or getattr(args, "output", None):
        payload = result.to_dict()
        rendered = dumps(payload, indent=2)
        if getattr(args, "output", None):
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(rendered)
            print(f"result -> {args.output}")
        else:
            print(rendered)
    else:
        print("=" * 60)
        print(" final_answer:")
        print(result.final_answer)
        print("-" * 60)
        print(f" confidence       : {result.confidence}")
        print(f" judge_trust_score: {result.judge_trust_score}")
        print(f" judge_passed     : {result.judge_passed}")
        print(f" n_shards         : {len(result.shards)}")
        print(f" n_features       : {len(result.features)}")
        print("=" * 60)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="llm-privacy-kit",
        description="隐私保护 LLM 调用链：local-first + privy + judgeguard",
    )
    sub = parser.add_subparsers(dest="command")

    p_run = sub.add_parser("run", help="运行隐私保护管道")
    _add_run_args(p_run)
    p_run.set_defaults(func=cmd_run)

    # 顶层也支持直接运行（无子命令）
    _add_run_args(parser)

    args = parser.parse_args(argv)
    if hasattr(args, "func"):
        return args.func(args)
    # 默认 run
    args.func = cmd_run
    return cmd_run(args)


def _add_run_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("-i", "--input", default=None, help="输入敏感文本")
    p.add_argument("-f", "--file", default=None, help="从文件读取输入")
    p.add_argument("--noise-ratio", type=float, default=0.05, help="privy 噪声比例")
    p.add_argument("--decoys", type=int, default=1, help="诱饵分片数量")
    p.add_argument("--cloud-mode", default="stub", choices=["stub", "openai"], help="云端模式")
    p.add_argument("--model", default=None, help="云端模型名")
    p.add_argument("--json", action="store_true", help="以 JSON 输出")
    p.add_argument("-o", "--output", default=None, help="输出 JSON 文件路径")
    p.add_argument("-v", "--verbose", action="store_true", help="详细日志")
    p.add_argument("--use-rich", action="store_true", help="rich 美化输出")


if __name__ == "__main__":
    sys.exit(main())
