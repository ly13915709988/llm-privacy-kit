"""结构化日志与可选 rich 美化输出。"""

from __future__ import annotations

import json
import logging
import sys
from typing import Any, Optional

try:  # 可选依赖
    import rich  # noqa: F401
    _RICH_AVAILABLE = True
except Exception:  # noqa: BLE001
    _RICH_AVAILABLE = False


def configure_logging(verbose: bool = False, use_rich: bool = False) -> logging.Logger:
    """配置包级日志。"""
    logger = logging.getLogger("llm_privacy_kit")
    if logger.handlers:
        return logger
    level = logging.DEBUG if verbose else logging.INFO
    logger.setLevel(level)
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    handler.setFormatter(logging.Formatter(fmt))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def log_stage(logger: logging.Logger, stage_log: Any, use_rich: bool = False) -> None:
    """输出阶段日志（结构化 JSON 行 + 可选 rich）。"""
    payload = stage_log.to_dict() if hasattr(stage_log, "to_dict") else stage_log
    line = json.dumps(payload, ensure_ascii=False)
    if use_rich and _RICH_AVAILABLE:
        try:
            from rich.console import Console
            from rich.syntax import Syntax

            Console().print(Syntax(line, "json", theme="monokai"))
            return
        except Exception:  # noqa: BLE001
            pass
    logger.info(line)


def dumps(obj: Any, indent: Optional[int] = None) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=indent, default=str)


__all__ = ["configure_logging", "log_stage", "dumps", "RICH_AVAILABLE"]

RICH_AVAILABLE = _RICH_AVAILABLE
