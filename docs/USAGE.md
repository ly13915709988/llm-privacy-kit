# llm-privacy-kit 文档

## 架构

`llm-privacy-kit` 把三个独立项目串成一条隐私保护的 LLM 调用链：

```
敏感输入
  → local-first：本地特征提取（原文永远不离开本地）
  → privy：分片 + 加噪 + 诱饵（ raising 重组代价）
  → 云端 LLM：对每个分片单独推理（云端只看到碎片）
  → 本地聚合：还原最终答案
  → judgeguard：审计 judge 可信度
  → 最终答案 + 置信度 + 审计报告
```

### 阶段说明

| 阶段 | 模块 | 作用 | 输出 |
|---|---|---|---|
| local_first.extract | `LocalFirstStage.extract` | 提取特征、生成本地映射 | `LocalResult` + `StageLog` |
| privy.shard | `PrivyStage.shard` | 分片、加噪、插入诱饵 | `SplitResult` + `shards` + `StageLog` |
| cloud_llm.call | `CloudLLMStage.run` | 逐片调用云端 LLM | `answers` + `StageLog` |
| aggregation.restore | `AggregationStage.run` | 聚合还原最终答案 | `final_answer` + `StageLog` |
| judge_audit.trust | `JudgeAuditStage.run` | 审计 judge 可信度 | `trust_score` + `passed` + `StageLog` |

### 置信度

最终 `confidence` 是五个阶段 `confidence.value` 的算术平均。每个阶段的置信度都是启发式，**不是**概率保证。

### 可插拔组件

- **云端调用器**：默认 `stub`（离线演示），可切 `openai` 模式（需 `OPENAI_API_KEY`），或传入自定义 `cloud_fn`。
- **judge**：默认 `make_stub_judge(seed=42)`，可注入真实 judgeguard `Judge` 与 `samples`。
- **rich 输出**：安装 `rich` 并加 `--use-rich`。

## 安装

```bash
pip install -e .          # 本地开发
pip install -e .[rich]    # 含 rich 美化输出
pip install llm-privacy-kit  # PyPI（未发布时不可用）
```

## CLI

```bash
llm-privacy-kit run -i "substance=methyl acrylate, temp=180, pressure=2.5"
llm-privacy-kit run -f input.txt --json -o result.json
llm-privacy-kit run --cloud-mode openai --model gpt-4o-mini -i "hello"
echo "data=x" | llm-privacy-kit run --json
```

### 参数

| 参数 | 默认 | 说明 |
|---|---|---|
| `-i/--input` | — | 输入敏感文本 |
| `-f/--file` | — | 从文件读取输入 |
| `--noise-ratio` | 0.05 | privy 噪声比例 |
| `--decoys` | 1 | 诱饵分片数量 |
| `--cloud-mode` | stub | `stub` 或 `openai` |
| `--model` | — | 云端模型名（openai 模式） |
| `--json` | false | 以 JSON 输出 |
| `-o/--output` | — | 输出 JSON 文件路径 |
| `-v/--verbose` | false | 详细日志 |
| `--use-rich` | false | rich 美化输出 |

## Python API

```python
from llm_privacy_kit import run_pipeline, PipelineConfig

result = run_pipeline("substance=methyl acrylate, temp=180, pressure=2.5")
print(result.final_answer)
print(result.confidence)
print(result.to_dict())
```

### 自定义云端调用器

```python
from llm_privacy_kit import PrivacyPipeline, PipelineConfig, make_cloud_caller

config = PipelineConfig(cloud_mode="stub")
pipeline = PrivacyPipeline(config=config)
result = pipeline.run("data=abc")
```

### 注入 judge

```python
from judgeguard import make_stub_judge, Sample, Candidate
from llm_privacy_kit import run_pipeline, PipelineConfig

judge = make_stub_judge(seed=7)
samples = [Sample(prompt="q", candidates=[Candidate(text="a")])]
result = run_pipeline("data=abc", config=PipelineConfig(), judge=judge, samples=samples)
```

## 限制与诚实声明

- 置信度为启发式，不是概率保证。
- `stub` 模式下云端调用不真实发生，仅用于演示与测试。
- privy 的"raise reassembly cost"是工程权衡，不是密码学证明。
- judgeguard 的 stub judge 不具备真实评估能力。
EOF
echo done