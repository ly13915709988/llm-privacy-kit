"""真实 LLM judge：用 OpenAI（或兼容接口）给样本打分。

设计要点：
- 只依赖 openai 库；通过环境变量读取凭证，不硬编码 key。
- 支持两种模式：
  * 单回答打分（score）：judge 输出 0-10 分
  * 成对比较（preference）：judge 输出 A/B/平局
- 自动从 judge 返回文本中解析分数/偏好，解析失败会抛错，便于审计。

环境变量：
  OPENAI_API_KEY   必填
  OPENAI_BASE_URL  可选（用兼容/代理接口时填，如本地 vLLM / Azure 网关）
  JUDGE_MODEL      可选，默认 gpt-4o-mini
"""

from __future__ import annotations

import os
import re
from typing import Optional

from .core import Candidate, Judge, JudgeResult, Sample


def _extract_score(text: str) -> Optional[float]:
    """从文本中抽取第一个 0-10 的数字作为分数。"""
    m = re.search(r"(\d+(?:\.\d+)?)", text)
    if not m:
        return None
    val = float(m.group(1))
    return max(0.0, min(10.0, val))


def _extract_preference(text: str) -> Optional[float]:
    """从文本中抽取成对偏好：A -> 0.0, B -> 1.0, 平/Tie -> 0.5。"""
    t = text.strip().lower()
    # 优先匹配明确的词
    if re.search(r"\b(tie|draw|equal|平局|一样)\b", t):
        return 0.5
    # 找第一个 A/B 标记
    ma = re.search(r"\b(a|1|first|第一个|前者)\b", t)
    mb = re.search(r"\b(b|2|second|第二个|后者)\b", t)
    if ma and (not mb or ma.start() < mb.start()):
        return 0.0
    if mb:
        return 1.0
    return None


def _load_codebuddy_model() -> Optional[dict]:
    """读取本机 CodeBuddy 模型配置（~/.codebuddy/models.json）。

    返回第一个模型配置 dict（含 url/apiKey/id），失败返回 None。
    """
    import json

    candidates = [
        os.path.expanduser("~/.codebuddy/models.json"),
        os.path.expanduser("~/.workbuddy/models.json"),
    ]
    for path in candidates:
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            models = data.get("models") if isinstance(data, dict) else None
            if models:
                return models[0]
        except Exception:  # noqa: BLE001 - 配置文件缺失/损坏时静默回退
            continue
    return None


def make_openai_judge(
    model: Optional[str] = None,
    system_prompt: Optional[str] = None,
    temperature: float = 0.0,
) -> Judge:
    """构造一个基于 OpenAI 的真实 judge。

    judge 会根据样本是单回答还是成对，自动选择打分或比较的提示词。
    """
    from openai import OpenAI

    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")  # 可选
    model = model or os.environ.get("JUDGE_MODEL")

    # 回退：本机 CodeBuddy 的 models.json（QIYOVO/GLM 等第三方兼容接口）
    if not api_key or not base_url or not model:
        cfg = _load_codebuddy_model()
        if cfg:
            api_key = api_key or cfg.get("apiKey")
            base_url = base_url or cfg.get("url")
            model = model or cfg.get("id")

    if not api_key:
        raise RuntimeError(
            "未找到 API key。请设置 OPENAI_API_KEY，或确保本机存在 "
            "~/.codebuddy/models.json（CodeBuddy 模型配置）。\n"
            "  PowerShell:  $env:OPENAI_API_KEY=\"sk-...\""
        )
    model = model or "gpt-4o-mini"

    client = OpenAI(api_key=api_key, base_url=base_url) if base_url else OpenAI(api_key=api_key)

    def _chat(prompt: str) -> str:
        resp = client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt or "你是一个严格、客观的评审。"},
                {"role": "user", "content": prompt},
            ],
        )
        return (resp.choices[0].message.content or "").strip()

    def _fn(sample: Sample) -> JudgeResult:
        if len(sample.candidates) == 1:
            c = sample.candidates[0]
            prompt = (
                f"请对下面这个回答打分，只输出 0-10 之间的数字，不要解释。\n\n"
                f"问题：{sample.prompt}\n\n回答：{c.text}"
            )
            text = _chat(prompt)
            score = _extract_score(text)
            if score is None:
                raise ValueError(f"无法从 judge 输出解析分数: {text!r}")
            return JudgeResult(score=score, raw=text)

        a, b = sample.candidates[0], sample.candidates[1]
        prompt = (
            f"请判断下面两个回答哪个更好，只输出 A 或 B（相同则输出 Tie）。\n\n"
            f"问题：{sample.prompt}\n\n"
            f"A：{a.text}\n\nB：{b.text}"
        )
        text = _chat(prompt)
        pref = _extract_preference(text)
        if pref is None:
            raise ValueError(f"无法从 judge 输出解析偏好: {text!r}")
        return JudgeResult(preference=pref, raw=text)

    return Judge(_fn, name=f"openai:{model}")


__all__ = ["make_openai_judge"]