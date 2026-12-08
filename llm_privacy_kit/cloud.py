"""云端 LLM 调用封装（默认 stub，可选 openai）。"""

from __future__ import annotations

import os
from typing import Callable, Optional


def _stub_cloud(prompt: str) -> str:
    return f"[cloud-stub] analysis based on features: {prompt[:120]}"


def make_openai_caller(model: str = "gpt-4o-mini", api_key: Optional[str] = None) -> Callable[[str], str]:
    """构造 openai 调用器；若 openai 未安装则抛出 ImportError。"""
    try:
        import openai  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise ImportError("openai not installed; install optional dependency") from exc

    key = api_key or os.environ.get("OPENAI_API_KEY")
    client = openai.OpenAI(api_key=key) if key else openai.OpenAI()

    def _call(prompt: str) -> str:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.choices[0].message.content or ""

    return _call


class CloudCaller:
    """统一云端调用器。"""

    def __init__(self, mode: str = "stub", model: str = "gpt-4o-mini", cloud_fn: Optional[Callable[[str], str]] = None):
        self.mode = mode
        self.model = model
        if cloud_fn is not None:
            self._fn = cloud_fn
        elif mode == "openai":
            self._fn = make_openai_caller(model=model)
        else:
            self._fn = _stub_cloud

    def call(self, prompt: str) -> str:
        return self._fn(prompt)

    def __call__(self, prompt: str) -> str:
        return self.call(prompt)


def make_cloud_caller(mode: str = "stub", model: str = "gpt-4o-mini", cloud_fn: Optional[Callable[[str], str]] = None) -> CloudCaller:
    return CloudCaller(mode=mode, model=model, cloud_fn=cloud_fn)


__all__ = ["CloudCaller", "make_cloud_caller", "make_openai_caller"]
