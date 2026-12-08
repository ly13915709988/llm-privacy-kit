"""分片器：把原始数据按维度拆成多个加噪分片。

策略：
- 按维度拆：物质/参数/术语分到不同分片
- 加噪：数值参数加高斯噪声，类别用模糊化
- 每片独立 session_id，降低云端关联概率
"""

from __future__ import annotations

import random
import uuid
from typing import Callable, Dict, List, Tuple

from .core import Secret, Shard, SplitResult


def _parse_kv(text: str) -> List[Tuple[str, str]]:
    """简单解析 key=value 或 key:value 形式的数据。"""
    pairs = []
    for part in text.replace("，", ",").replace("；", ";").split(","):
        part = part.strip()
        if not part:
            continue
        for sep in ("=", ":"):
            if sep in part:
                k, v = part.split(sep, 1)
                pairs.append((k.strip(), v.strip()))
                break
    return pairs


def _noise_value(value: str, noise_ratio: float, rng: random.Random) -> str:
    """对数值加高斯噪声。"""
    try:
        num = float(value)
        noisy = num * (1 + rng.gauss(0, noise_ratio))
        return f"{noisy:.2f}"
    except ValueError:
        return value  # 非数值原样返回


def make_splitter(
    noise_ratio: float = 0.05,
    n_sessions: int = 3,
) -> Callable[[str], SplitResult]:
    """构造一个分片器。"""

    def _split(text: str) -> SplitResult:
        rng = random.Random()
        pairs = _parse_kv(text)
        vault: Dict[str, str] = {}
        shards: List[Shard] = []

        # 按维度分组：偶数位→物质/术语，奇数位→参数
        dim_groups: Dict[str, List[Tuple[str, str]]] = {"entity": [], "param": []}
        for i, (k, v) in enumerate(pairs):
            target = "param" if i % 2 == 1 else "entity"
            dim_groups[target].append((k, v))

        # 为每个维度生成分片
        sid = 0
        for dim, items in dim_groups.items():
            if not items:
                continue
            session_id = f"sess-{uuid.uuid4().hex[:8]}"
            lines = []
            secrets: List[Secret] = []
            for k, v in items:
                alias = f"{dim[:3].upper()}_{sid}_{len(secrets)}"
                vault[alias] = v
                if dim == "param":
                    v_out = _noise_value(v, noise_ratio, rng)
                else:
                    v_out = alias  # 实体直接替换为代号
                lines.append(f"{k}={v_out}")
                secrets.append(Secret(kind=dim, value=v, alias=alias))
            shards.append(Shard(
                shard_id=sid,
                session_id=session_id,
                prompt="分析以下数据：\n" + "\n".join(lines),
                secrets=secrets,
            ))
            sid += 1

        return SplitResult(shards=shards, vault=vault, strategy="dim-split+noise")

    return _split


def split(text: str, noise_ratio: float = 0.05) -> SplitResult:
    """便捷函数：默认分片器。"""
    return make_splitter(noise_ratio=noise_ratio)(text)