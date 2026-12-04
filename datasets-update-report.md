# 数据目录更新报告

> 运行时间：2026-12-04T23:56:58Z；模式：metadata+discovery。

## 本次概览

| 指标 | 数量 |
|---|---:|
| canonical 资产 | 175 |
| 已跟踪 Hugging Face 仓库 | 101 |
| 本次成功刷新 | 101 |
| 刷新失败 | 0 |
| 元数据变化 | 9 |
| 本次新候选 | 2 |
| 累计待审核候选 | 213 |
| 执行发现查询 | 35 |

## 元数据变化

| 仓库 | 关联资产 | 变化字段 |
|---|---|---|
| [`Anthropic/hh-rlhf`](https://huggingface.co/datasets/Anthropic/hh-rlhf) | [`hh_rlhf`](https://huggingface.co/datasets/Anthropic/hh-rlhf) | `likes` |
| [`HuggingFaceH4/MATH-500`](https://huggingface.co/datasets/HuggingFaceH4/MATH-500) | [`math_500`](https://huggingface.co/datasets/HuggingFaceH4/MATH-500) | `likes` |
| [`Idavidrein/gpqa`](https://huggingface.co/datasets/Idavidrein/gpqa) | [`gpqa_diamond`](https://huggingface.co/datasets/Idavidrein/gpqa) | `likes` |
| [`MMMU/MMMU_Pro`](https://huggingface.co/datasets/MMMU/MMMU_Pro) | [`mmmu_pro_standard10`](https://huggingface.co/datasets/MMMU/MMMU_Pro) | `likes` |
| [`Salesforce/xlam-function-calling-60k`](https://huggingface.co/datasets/Salesforce/xlam-function-calling-60k) | [`xlam_function_calling`](https://huggingface.co/datasets/Salesforce/xlam-function-calling-60k) | `likes` |
| [`TIGER-Lab/MMLU-Pro`](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | [`mmlu_pro`](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | `likes` |
| [`databricks/databricks-dolly-15k`](https://huggingface.co/datasets/databricks/databricks-dolly-15k) | [`dolly_15k`](https://huggingface.co/datasets/databricks/databricks-dolly-15k) | `likes` |
| [`deepmind/code_contests`](https://huggingface.co/datasets/deepmind/code_contests) | [`codecontests`](https://huggingface.co/datasets/deepmind/code_contests) | `likes` |
| [`facebook/natural_reasoning`](https://huggingface.co/datasets/facebook/natural_reasoning) | [`natural_reasoning`](https://huggingface.co/datasets/facebook/natural_reasoning) | `likes` |

## 新发现候选（仅待审核）

| 仓库 | 建议分类 | 分数 | 状态 |
|---|---|---:|---|
| [`emgena/code_reasoning_mutable_default_arg_guard_teaser`](https://huggingface.co/datasets/emgena/code_reasoning_mutable_default_arg_guard_teaser) | `code` | 7.0 | pending_review |
| [`emilymcf/tts-human-preferences-featurized-audio`](https://huggingface.co/datasets/emilymcf/tts-human-preferences-featurized-audio) | `preference` | 9.0 | pending_review |

## 错误与限制

_本次没有刷新错误。_

- 外部 API 元数据不等于数据内容审计；许可变化、revision 固定和样本级验证仍需人工完成。
- 自动分类分数表示关键词相关度，不代表数据质量或训练适用性。
- 更新器不会修改原有 42 项保留关系，也不会把候选资产自动写入训练清单。
