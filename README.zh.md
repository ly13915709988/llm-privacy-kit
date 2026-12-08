# llm-privacy-kit

[English](README.md) | [中文](README.zh.md)

> **隐私保护 LLM 调用链：local-first + privy + judgeguard 集成。**
> 单一 CLI：本地特征提取 → 分片加噪 → 云端 LLM → 本地还原 → judge 可信度审计。

## 架构

```
敏感输入
  → local-first：本地特征提取（原文不出本机）
  → privy：分片 + 加噪 + 诱饵
  → 云端 LLM：每分片推理（服务商只看到碎片）
  → 本地聚合：还原结果
  → judgeguard：审计 judge 可信度
  → 最终答案 + 置信度 + 审计报告
```

## 快速开始

```bash
pip install -e .
llm-privacy-kit run -i "物质=甲基丙烯酸甲酯, 温度=180, 压力=2.5"
```

## 特性

- **零第三方依赖**（可选：rich, openai）
- **结构化 JSON 日志**，每阶段含置信度
- **可组合**：单独使用各阶段或完整管道
- **诚实标注**：输出置信区间，不虚假保证

## 组件

| 组件 | 角色 | 保证强度 |
|---|---|---|
| local-first | 本地特征提取 | 云端永远拿不到原文 |
| privy | 单云端分片代理 | 提高拼凑成本 |
| judgeguard | LLM-as-a-Judge 审计器 | judge 可信度评分 |

## 许可证

MIT
