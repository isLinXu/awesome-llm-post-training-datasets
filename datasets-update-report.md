# 数据目录更新报告

> 运行时间：2026-12-29T01:07:47Z；模式：metadata+discovery。

## 本次概览

| 指标 | 数量 |
|---|---:|
| canonical 资产 | 196 |
| 已跟踪 Hugging Face 仓库 | 122 |
| 本次成功刷新 | 121 |
| 刷新失败 | 1 |
| 实质性元数据变化（`sha`/`last_modified`/`license`/`gated`/`private`/`disabled`） | 0 |
| 仅统计指标变化（`downloads`/`likes`） | 121 |
| 本次新候选 | 3 |
| 累计待审核候选 | 321 |
| 执行发现查询 | 35 |

## 实质性元数据变化

_本次没有已跟踪仓库的实质性元数据变化。_

_另有 121 个仓库仅发生 `downloads`/`likes` 波动，已更新至当前快照且不写入历史栈。_

## 新发现候选（仅待审核）

| 仓库 | 建议分类 | 分数 | 状态 |
|---|---|---:|---|
| [`SleshAI/web-agent-trajectories-preview`](https://huggingface.co/datasets/SleshAI/web-agent-trajectories-preview) | `agent_browser` | 8.5 | pending_review |
| [`labhounds/ai-agent-prompt-injection-test`](https://huggingface.co/datasets/labhounds/ai-agent-prompt-injection-test) | `agent_safety` | 7.0 | pending_review |
| [`killuminato/genai-prompt-injection-mcp-redteam-dataset-kit-sample`](https://huggingface.co/datasets/killuminato/genai-prompt-injection-mcp-redteam-dataset-kit-sample) | `agent_safety` | 6.5 | pending_review |

## 错误与限制

- `yxwang/SafeVid-350K`：请求失败 https://huggingface.co/api/datasets/yxwang/SafeVid-350K: HTTP Error 401: Unauthorized

- 外部 API 元数据不等于数据内容审计；许可变化、revision 固定和样本级验证仍需人工完成。
- 自动分类分数表示关键词相关度，不代表数据质量或训练适用性。
- 更新器不会修改人工维护的 canonical 总表与保留关系，也不会把候选资产自动写入训练清单。
