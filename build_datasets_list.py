from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote
import yaml

ROOT = Path(__file__).resolve().parent
TODAY = "2026-11-09"
D = []
CAPS = {
    "general_chat", "knowledge_recall", "multilingual", "chinese", "multiturn",
    "precise_if", "long_context", "grounded_citation", "general_reasoning",
    "math_sft", "math_rlvr", "code_sft", "code_rlvr", "tool_calling",
    "multistep_tool", "preference_rm", "safety_moderation", "safe_refusal",
    "overrefusal", "process_reward", "search_agent", "swe_agent", "domain_adaptation",
    "long_output", "browser_agent", "agent_safety",
}

def a(id, name, category, stages, tier, value, unit, note, url, repo, lic, comm,
      access, fmt, caps, risks, rec, verified="official_checked", relations=None,
      split="train", config=None, sha=None, checked_at=TODAY):
    assert set(caps) <= CAPS, (id, set(caps) - CAPS)
    source = {
        "provider": "huggingface" if repo and "/" in repo else ("local" if access == "local" else "official_project"),
        "repo_id": repo, "url": url, "split": split,
        "revision_policy": "pin_immutable_revision_before_use",
    }
    if config:
        source["config"] = config
    if sha:
        source["observed_revision"] = sha
    D.append({
        "id": id, "name": name, "category": category, "stages": stages,
        "usage_tier": tier, "modalities": ["text"],
        "scale": {"value": value, "unit": unit, "note": note},
        "source": source,
        "data_format": fmt, "capabilities": caps,
        "license": {"id": lic, "commercial_status": comm,
                    "upstream_and_teacher_terms_review_required": comm != "internal_review_required"},
        "access": access, "risks": risks, "recommendation": rec,
        "train_prohibited": tier == "eval_only",
        "eval_isolation_required": tier == "eval_only",
        "relations": relations or [],
        "verification": {"status": verified, "checked_at": checked_at},
    })

def old(*args, **kwargs):
    kwargs["verified"] = "official_checked_previous"
    return a(*args, **kwargs)

# 原有 42 项：保留原报告的官方来源、规模和风险口径。
old("dolci_instruct_sft", "Dolci-Instruct-SFT", "general_sft", ["sft"], "core", 2150000, "samples", "约 215 万；多能力、多语言混合集", "https://huggingface.co/datasets/allenai/Dolci-Instruct-SFT", "allenai/Dolci-Instruct-SFT", "ODC-By-1.0", "allowed_with_obligations", "public", "messages", ["general_chat", "knowledge_recall", "multilingual", "chinese", "precise_if"], ["混合集上游与教师条款仍需逐项审查"], ["作为通用主集候选；不要与其他大合集无去重叠加"])
old("nemotron_cascade_2_sft", "Nemotron-Cascade-2-SFT-Data", "general_sft", ["sft"], "optional", 15870000, "samples", "约 1,587 万；含 Agent、SWE、安全和长上下文", "https://huggingface.co/datasets/nvidia/Nemotron-Cascade-2-SFT-Data", "nvidia/Nemotron-Cascade-2-SFT-Data", "NVIDIA Open Model License", "review_required", "public", "messages", ["general_chat", "knowledge_recall", "long_context"], ["自定义模型许可", "全量训练成本高且子集异质"], ["按来源、长度和质量抽样后做大规模消融"])
old("tulu3_sft_mixture", "Tulu 3 SFT Mixture", "general_sft", ["sft"], "core", 939344, "samples", "最终公开 SFT 配方样本数", "https://huggingface.co/datasets/allenai/tulu-3-sft-mixture", "allenai/tulu-3-sft-mixture", "ODC-By-1.0", "allowed_with_obligations", "public", "messages", ["general_chat", "knowledge_recall", "multiturn", "precise_if"], ["含多上游数据，仍需谱系和教师条款审查"], ["作为成熟配比与去污基线；与 Dolci 二选一为主"], relations=[{"type": "overlap", "target": "wildchat", "action": "upstream_license_and_source_deduplicate"}, {"type": "overlap", "target": "no_robots", "action": "upstream_noncommercial_subset_review"}, {"type": "overlap", "target": "openmathinstruct2", "action": "upstream_license_and_source_deduplicate"}])
old("smoltalk2", "SmolTalk2", "general_sft", ["sft"], "optional", 2000000, "samples", "约 200 万；含数学、代码、多轮和工具子集", "https://huggingface.co/blog/smollm3", None, "mixed-review-required", "review_required", "public", "messages", ["general_chat", "knowledge_recall", "multiturn"], ["多上游混合，不能只凭合集标签推断权利"], ["中小模型多能力 SFT；逐子集固定版本"])
old("no_robots", "No Robots", "general_sft", ["sft"], "research_only", 10000, "conversations", "约 1 万条人工编写对话", "https://huggingface.co/datasets/HuggingFaceH4/no_robots", "HuggingFaceH4/no_robots", "CC-BY-NC-4.0", "noncommercial", "public", "messages", ["general_chat", "multiturn"], ["非商用", "规模不足以独立建立广泛能力"], ["用于非商用人工风格基准和小数据冷启动"])
old("oasst2", "OpenAssistant OASST2", "multilingual", ["sft", "preference"], "optional", None, "message_tree", "35 种语言；按消息树路径抽取后再计数", "https://arxiv.org/html/2304.07327v3", None, "Apache-2.0", "allowed_with_obligations", "public", "conversation_trees", ["general_chat", "multilingual", "multiturn", "preference_rm"], ["原始结构不是平铺对话", "各语言质量不均"], ["多语言人工对话与偏好研究补集"])
old("lima", "LIMA", "general_sft", ["sft"], "research_only", 1000, "samples", "精选小样本风格对齐集", "https://arxiv.org/html/2305.11206v4", None, "CC-BY-NC-SA-4.0", "noncommercial", "public", "instruction_response", ["general_chat"], ["非商用及相同方式共享义务", "不能外推为全能力训练配方"], ["仅用于非商用小数据质量消融"])
old("wildchat", "WildChat", "general_sft", ["sft"], "optional", 650000, "conversations", "约 65 万对话、100 万轮次、204 种语言", "https://arxiv.org/html/2405.01470v3", None, "mixed-review-required", "review_required", "public", "real_user_conversations", ["general_chat", "multilingual", "multiturn"], ["隐私、毒性、语言错标、提示注入和服务条款"], ["只作受控真实分布补充，不作默认干净主集"])
old("coig_pc_lite", "COIG-PC-Lite", "chinese", ["sft"], "core", 52232, "samples", "中文指令样本精确数", "https://huggingface.co/datasets/BAAI/COIG-PC-Lite", "BAAI/COIG-PC-Lite", "Apache-2.0（项目口径）；HF unknown", "review_required", "public", "instruction_input_output", ["chinese"], ["当前 HF 许可字段 unknown，商用前必须核对固定版本许可原文"], ["中文候选补集；完成许可复核后再进入商用默认配方"])
old("coig_cqia", "COIG-CQIA", "chinese", ["sft"], "research_only", 48373, "samples", "23 个中文互联网来源", "https://arxiv.org/html/2403.18058v2", None, "CC-BY-NC-4.0", "noncommercial", "public", "instruction_response", ["chinese"], ["非商用", "隐私、事实性和论坛噪声"], ["非商用中文分布研究补集"])
old("belle", "BELLE", "chinese", ["sft"], "research_only", 1500000, "samples", "约 150 万中文 Self-Instruct", "https://github.com/LianjiaTech/BELLE", None, "research-only-custom", "noncommercial", "public", "instruction_response", ["chinese"], ["项目禁止商用", "模板化和教师错误"], ["仅作非商用中文合成数据基线"])
old("firefly", "Firefly", "chinese", ["sft"], "research_only", 1150000, "samples", "约 115 万、23 类中文任务", "https://github.com/yangjianxin1/Firefly", None, "CC-BY-NC-SA-4.0", "noncommercial", "public", "instruction_response", ["chinese"], ["非商用及相同方式共享义务"], ["非商用中文多任务训练"])
old("openthoughts3", "OpenThoughts3", "reasoning", ["sft"], "optional", 1200000, "samples", "约 120 万；数学、科学、代码和谜题", "https://arxiv.org/html/2506.04178v1", None, "review-required", "review_required", "manual", "reasoning_messages", ["general_reasoning", "math_sft"], ["答案正确不代表过程严谨", "版本、许可和教师条款需固定后复核"], ["长推理蒸馏候选；先做过程抽检与长度消融"])
old("numina_math_cot", "NuminaMath-CoT", "math", ["sft"], "optional", 860000, "samples", "约 86 万数学 CoT", "https://github.com/project-numina/aimo-progress-prize", None, "review-required", "review_required", "public", "problem_cot_answer", ["general_reasoning", "math_sft"], ["母题重复和公开数学基准重叠"], ["数学 SFT；按母题去污后使用"], relations=[{"type": "overlap", "target": "math_500", "action": "parent_problem_decontaminate"}, {"type": "overlap", "target": "gsm8k_test", "action": "parent_problem_decontaminate"}, {"type": "overlap", "target": "omni_math", "action": "parent_problem_decontaminate"}])
old("openmath_reasoning", "OpenMathReasoning", "math", ["sft"], "core", 3200000, "cot_samples", "约 320 万 CoT；另有约 170 万 TIR，分开使用不相加", "https://huggingface.co/datasets/nvidia/OpenMathReasoning", "nvidia/OpenMathReasoning", "CC-BY-4.0", "allowed_with_obligations", "public", "problem_solution_answer", ["general_reasoning", "math_sft"], ["长序列成本和教师偏差", "CoT/TIR 格式不同"], ["数学蒸馏主候选；CoT 与 TIR 分 profile"])
old("s1k", "s1K", "reasoning", ["sft"], "research_only", 1000, "samples", "约 1,000 条高难筛选样本", "https://arxiv.org/html/2501.19393v1", None, "review-required", "review_required", "public", "problem_reasoning_answer", ["general_reasoning"], ["结论依赖基座与筛选方法", "许可按发布版本复核"], ["小样本推理冷启动研究，不作通用底座"])
old("limo", "LIMO", "reasoning", ["sft"], "research_only", 817, "samples", "817 条精选推理样本", "https://arxiv.org/html/2502.03387v1", None, "review-required", "review_required", "public", "problem_reasoning_answer", ["general_reasoning"], ["小样本结论不可泛化到所有 Base"], ["推理激活假设和数据质量消融"])
old("kodcode", "KodCode-V1", "code", ["sft", "rlvr"], "optional", 447000, "problem_solution_test_triples", "约 44.7 万题目—解答—测试三元组", "https://arxiv.org/html/2503.02951", None, "review-required", "review_required", "manual", "problem_solution_tests", ["code_sft", "code_rlvr"], ["测试覆盖与环境依赖", "许可需按固定版本复核"], ["沙箱重跑后用于代码 SFT 或 RLVR"])
old("acecode_87k", "AceCode-87K", "rlvr_code", ["rlvr"], "core", 87000, "problems", "约 8.7 万带合成筛选测试的题", "https://arxiv.org/html/2502.01718v4", None, "review-required", "review_required", "manual", "prompt_tests_verifier", ["code_rlvr"], ["公开测试过拟合", "需独立隐藏测试和资源限制"], ["轻量代码 RLVR 候选；验证器签署后启用"])
old("magicoder", "Magicoder OSS-Instruct / Self-OSS-Instruct", "code", ["sft"], "optional", 75000, "samples", "OSS-Instruct 约 75K；Self-OSS-Instruct 另约 50K", "https://arxiv.org/html/2312.02120v2", None, "mixed-review-required", "review_required", "public", "instruction_code_response", ["code_sft"], ["不自带可靠单元测试", "开源代码启发不等于统一许可"], ["代码指令入门补集；逐来源审查"])
old("xlam_function_calling", "xLAM / APIGen", "tool", ["sft"], "core", 60000, "samples", "约 6 万函数调用样本", "https://huggingface.co/datasets/Salesforce/xlam-function-calling-60k", "Salesforce/xlam-function-calling-60k", "CC-BY-4.0", "review_required", "gated_terms", "query_tools_answers", ["tool_calling"], ["需登录接受访问条件，页面含研究用途声明", "Schema 过期与不可执行样本"], ["接受并归档条件、完成执行验证后作为精确调用主候选"])
old("toolace", "ToolACE", "tool", ["sft"], "core", 11512, "dialogues", "含多轮、并行调用和无需调用情形", "https://arxiv.org/html/2409.00917v1", None, "review-required", "review_required", "manual", "tool_conversations", ["tool_calling", "multistep_tool", "multiturn"], ["许可与字段按固定版本复核", "真实业务工具分布仍需自有数据"], ["多轮、并行和拒调能力补集"])
old("glaive_function_calling_v2", "Glaive-function-calling-v2", "tool", ["sft"], "optional", 113305, "samples", "函数调用样本精确数", "https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2", "glaiveai/glaive-function-calling-v2", "Apache-2.0", "allowed_with_obligations", "public", "function_call_messages", ["tool_calling"], ["近重复", "并非全部代表现实 API"], ["格式基线补集；近重复去重和 Schema 验证后使用"])
old("hh_rlhf", "HH-RLHF", "preference", ["preference", "reward_model"], "optional", 169352, "preference_pairs", "人工偏好对；含有用性和无害性子集", "https://huggingface.co/datasets/Anthropic/hh-rlhf", "Anthropic/hh-rlhf", "MIT", "allowed_with_obligations", "public", "prompt_chosen_rejected", ["preference_rm", "safe_refusal"], ["有害、偏见和隐私文本", "历史偏好不等于现代安全规范"], ["经典偏好与奖励模型基线；隔离危险内容"])
old("shp", "SHP", "preference", ["preference", "reward_model"], "optional", 385563, "raw_preference_samples", "不要与 SHP-2 的约 480 万行混淆", "https://huggingface.co/datasets/stanfordnlp/SHP", "stanfordnlp/SHP", "unknown", "review_required", "public", "reddit_preference_pairs", ["preference_rm"], ["许可字段不明确", "点赞不等于事实或安全"], ["领域化人类偏好研究；先复核权利"])
old("helpsteer", "HelpSteer", "preference", ["reward_model", "preference"], "optional", 37120, "scored_responses", "多维评分响应", "https://arxiv.org/html/2406.08673v1", None, "review-required", "review_required", "public", "multi_attribute_scores", ["preference_rm"], ["与 HelpSteer2 版本和规模不可混写"], ["属性奖励模型研究的旧版基线"])
old("helpsteer2", "HelpSteer2", "preference", ["preference", "reward_model"], "core", 21362, "responses", "约 1 万独立提示，可构造约 1 万偏好对", "https://huggingface.co/datasets/nvidia/HelpSteer2", "nvidia/HelpSteer2", "CC-BY-4.0", "allowed_with_obligations", "public", "multi_attribute_scores", ["preference_rm"], ["响应数不等于提示数", "需检查同提示标注一致性和来源"], ["细粒度奖励模型与 DPO 首选候选之一"])
old("ultrafeedback", "UltraFeedback", "preference", ["preference", "reward_model"], "optional", 63967, "prompts", "约 34 万个回答评分", "https://huggingface.co/datasets/openbmb/UltraFeedback", "openbmb/UltraFeedback", "MIT", "review_required", "public", "multi_response_ai_feedback", ["preference_rm"], ["GPT-4 教师服务条款", "自动评分偏差和上游谱系"], ["AI 反馈补集；教师条款通过后使用"])
old("nectar", "Nectar", "preference", ["preference", "reward_model"], "optional", 183000, "prompts", "每题 7 回答，可构造约 380 万对；构造对数不等于独立样本数", "https://huggingface.co/datasets/berkeley-nest/Nectar", "berkeley-nest/Nectar", "Apache-2.0", "review_required", "public", "ranked_multi_responses", ["preference_rm"], ["GPT-4 输出条款和底层提示来源", "偏好对数量膨胀"], ["多回答排序研究；按独立提示规划采样"])
old("pku_saferlhf", "PKU-SafeRLHF / BeaverTails", "safety", ["preference", "reward_model", "sft"], "research_only", 44600, "prompts", "另有 265K QA 安全标签、166.8K 偏好样本", "https://github.com/PKU-Alignment/beavertails", None, "CC-BY-NC-4.0", "noncommercial", "public", "safety_labels_and_preferences", ["safe_refusal", "safety_moderation"], ["非商用", "危险内容与过拒风险"], ["非商用安全奖励和有用性／无害性双目标研究"])
old("dapo_math_17k", "DAPO-Math-17k", "rlvr_math", ["rlvr"], "core", 17000, "problems", "prompt + reward_model.ground_truth", "https://huggingface.co/datasets/BytedTsinghua-SIA/DAPO-Math-17k", "BytedTsinghua-SIA/DAPO-Math-17k", "Apache-2.0", "allowed_with_obligations", "public", "prompt_answer_verifier", ["math_rlvr"], ["答案归一化与基准重复"], ["数学 RLVR 快速闭环主候选"])
old("deepscaler_preview", "DeepScaleR-Preview-Dataset", "rlvr_math", ["rlvr"], "core", 40000, "problems", "约 4 万题，带答案和参考解答", "https://huggingface.co/datasets/agentica-org/DeepScaleR-Preview-Dataset", "agentica-org/DeepScaleR-Preview-Dataset", "MIT", "allowed_with_obligations", "public", "problem_answer_solution", ["math_rlvr"], ["部分参考解答与最终答案可能不一致"], ["主要使用题目＋最终答案；不盲信 solution"])
old("deepmath_103k", "DeepMath-103K", "rlvr_math", ["rlvr"], "optional", 103000, "problems", "约 95K 难度 5–9、8K 难度 3–5", "https://arxiv.org/html/2504.11456v2", None, "review-required", "review_required", "manual", "prompt_answer_verifier", ["math_rlvr"], ["选择／判断题猜测奖励", "许可按固定版本复核"], ["高难数学 RL 课程候选；转开放题或降低可猜性"])
old("big_math_rl_verified", "Big-Math-RL-Verified", "rlvr_math", ["rlvr"], "core", 251122, "problems", "含 47,010 选择题改开放题与指定模型 solve rate", "https://huggingface.co/datasets/SynthLabsAI/Big-Math-RL-Verified", "SynthLabsAI/Big-Math-RL-Verified", "Apache-2.0", "allowed_with_obligations", "gated_terms", "prompt_answer_verifier", ["math_rlvr"], ["需接受访问条件", "solve rate 不是所有 Base 的通用难度", "共同上游污染"], ["访问条件归档后作为大规模数学 RLVR 候选"])
old("skywork_or1_rl", "Skywork-OR1-RL-Data", "rlvr_math", ["rlvr"], "optional", 105000, "math_problems", "另有约 13.7K 代码题，分别计数和验证", "https://huggingface.co/datasets/Skywork/Skywork-OR1-RL-Data", "Skywork/Skywork-OR1-RL-Data", "unknown", "review_required", "public", "prompt_answer_or_tests", ["math_rlvr", "code_rlvr"], ["许可不明确", "多模型难度不可直接迁移"], ["许可复核后作联合数学／代码 RL 补集"])
old("verinstruct", "VerInstruct", "rlvr_if", ["rlvr"], "core", 22000, "samples", "约 2.2 万带规则或 LLM 验证信号的指令样本", "https://aclanthology.org/2025.emnlp-main.1542/", None, "review-required", "review_required", "public", "prompt_constraints_verifier", ["precise_if"], ["LLM 验证器不等于绝对可验证", "表面约束过拟合"], ["精确指令 RLVR；硬规则与 LLM 判断分报"])
old("prm800k", "PRM800K", "process_reward", ["prm"], "optional", 800000, "step_labels", "另含 7.5 万解答、1.2 万题", "https://github.com/openai/prm800k", None, "MIT", "allowed_with_obligations", "public", "step_level_human_labels", ["process_reward"], ["训练集纳入 4.5K MATH 测试题，MATH 切分污染风险极高"], ["数学 PRM 主候选；严格执行官方切分与独立时间外评测"], relations=[{"type": "overlap", "target": "math_500", "action": "math_split_decontamination_required"}])
old("math_shepherd", "Math-Shepherd", "process_reward", ["prm"], "research_only", 445000, "automatic_step_labels", "约 40–44.5 万，论文口径有差异", "https://arxiv.org/abs/2312.08935", None, "no-explicit-license", "review_required", "public", "automatic_step_labels", ["process_reward"], ["结果回推不等于每步因果正确", "无明确许可"], ["仅限许可明确后的 PRM 研究，不标 Apache"])
old("swe_gym", "SWE-Gym", "agent_swe", ["agent_sft", "agent_rl"], "optional", 2438, "executable_tasks", "论文 SFT 仅使用 491 条成功轨迹", "https://arxiv.org/abs/2412.21139", None, "mixed-review-required", "review_required", "manual", "repo_tasks_environment_trajectories", ["swe_agent"], ["任务数不等于轨迹数", "仓库提交、依赖、测试与许可需固定"], ["仓库级 Agent 小闭环候选"])
old("swe_smith", "SWE-smith", "agent_swe", ["agent_sft", "agent_rl"], "optional", 52000, "task_instances", "当前约 52K 任务、26K 轨迹、250+ 环境；训练子集另计", "https://github.com/SWE-bench/SWE-smith", None, "mixed-review-required", "review_required", "manual", "repo_tasks_environment_trajectories", ["swe_agent"], ["任务、轨迹和实际训练子集不可混计", "版本口径会变化"], ["大规模 SWE 环境和轨迹生成候选"])
old("r2e_gym", "R2E-Gym", "agent_swe", ["agent_sft", "agent_rl"], "optional", 8100, "executable_tasks", "约 8.1K 可执行任务", "https://r2e-gym.github.io/", None, "mixed-review-required", "review_required", "manual", "repo_tasks_environment", ["swe_agent"], ["同仓库随机切分泄漏", "环境与底层代码许可分离"], ["仓库级 Agent RL；按仓库隔离切分"])
old("search_r1", "Search-R1", "agent_search", ["agent_rl"], "optional", 169615, "questions", "NQ 79,168 + HotpotQA 90,447 的可复现训练口径", "https://github.com/PeterGriffinJin/Search-R1", None, "mixed-review-required", "review_required", "manual", "questions_retriever_answer_reward", ["search_agent"], ["检索器、语料快照和动作空间决定可复现性", "上游数据许可分离"], ["端到端搜索 RL 基线；环境观测屏蔽策略梯度"])

# 新增 18 项训练／研究资产。
a("aya_dataset", "Aya Dataset", "multilingual", ["sft"], "core", None, "instruction_pairs", "含 original-annotations 与 re-annotations；当前语言标签与历史论文口径不同，须按固定版本计数", "https://huggingface.co/datasets/CohereLabs/aya_dataset", "CohereLabs/aya_dataset", "Apache-2.0", "allowed_with_obligations", "public", "inputs_targets_language", ["multilingual", "general_chat"], ["与 Aya Collection 内嵌 Aya-Dataset 记录重复", "版本语言数不可混写"], ["多语言人工数据主补集；固定 config 后统计语言与样本数"], relations=[{"type": "overlap", "target": "aya_collection", "action": "deduplicate_by_source_and_content"}])
a("aya_collection", "Aya Collection", "multilingual", ["sft"], "optional", None, "task_instances", "多来源模板化合集；含 dataset_name=Aya-Dataset 的记录", "https://huggingface.co/datasets/CohereLabs/aya_collection", "CohereLabs/aya_collection", "Apache-2.0", "allowed_with_obligations", "public", "templated_instruction_tasks", ["multilingual", "knowledge_recall"], ["与 Aya Dataset 直接相加会重复", "多上游任务需来源级去重"], ["多语言任务补集；先按 dataset_name、语言和文本去重"], relations=[{"type": "overlap", "target": "aya_dataset", "action": "deduplicate_by_source_and_content"}])
a("openhermes_2_5", "OpenHermes-2.5", "general_sft", ["sft"], "optional", 1000000, "samples", "约百万级 GPT-4 合成多源合集；legacy", "https://huggingface.co/datasets/teknium/OpenHermes-2.5", "teknium/OpenHermes-2.5", "unknown", "review_required", "public", "conversations_human_gpt", ["general_chat"], ["本次数据卡未见明确许可", "多源重复和教师条款"], ["仅作 legacy 可选集，不作为新默认主集"])
a("infinity_instruct", "Infinity-Instruct", "general_sft", ["sft"], "optional", 7449106, "samples", "此处固定为 7M config；3M/0613/0625/Gen 等配置分别计数", "https://huggingface.co/datasets/BAAI/Infinity-Instruct", "BAAI/Infinity-Instruct", "CC-BY-SA-4.0", "review_required", "gated_terms", "multi_source_instructions", ["general_chat", "chinese"], ["需登录接受条件", "上游含 OpenHermes/FLAN/BELLE/COIG-CQIA/WildChat，继承许可与重复风险"], ["可选大合集；不直接作为默认商用主集"], relations=[{"type": "overlap", "target": "openhermes_2_5", "action": "source_level_deduplicate"}, {"type": "overlap", "target": "wildchat", "action": "source_level_deduplicate"}, {"type": "overlap", "target": "belle", "action": "source_level_license_and_deduplication"}, {"type": "overlap", "target": "coig_cqia", "action": "source_level_license_and_deduplication"}])
a("tulu3_persona_if", "Tulu 3 Persona Instruction Following", "instruction_following", ["sft"], "core", 29980, "instruction_response_pairs", "25 类可验证约束；messages + constraints", "https://huggingface.co/datasets/allenai/tulu-3-sft-personas-instruction-following", "allenai/tulu-3-sft-personas-instruction-following", "ODC-By-1.0", "allowed_with_obligations", "public", "messages_constraints", ["precise_if"], ["以英文合成数据为主", "约束标签不等于每条响应均已程序验证"], ["精确指令 SFT 主补集；训练前运行确定性约束检查"])
a("longalign_10k", "LongAlign-10k", "long_context", ["sft"], "optional", 9888, "samples", "当前 train 9,888；名称口径 10K，长度约 8K–64K", "https://huggingface.co/datasets/zai-org/LongAlign-10k", "zai-org/LongAlign-10k", "unknown", "review_required", "public", "long_context_messages", ["long_context", "multiturn"], ["当前 HF 未见明确许可字段", "长输入不等于长输出或引用能力"], ["长输入对齐补集；许可复核与长度 token 配比后使用"])
a("longcite_45k", "LongCite-45k", "long_context", ["sft"], "core", 45000, "samples", "名称口径约 45K；中英文长文句级引用", "https://huggingface.co/datasets/zai-org/LongCite-45k", "zai-org/LongCite-45k", "Apache-2.0", "allowed_with_obligations", "public", "long_document_prompt_cited_response", ["long_context", "grounded_citation", "chinese"], ["引用格式需保留", "应抽检引用支持与空引用"], ["长文 grounded generation 与句级引用主补集"])
a("natural_reasoning", "NaturalReasoning", "reasoning", ["sft"], "research_only", 1100000, "questions", "公开 110 万子集；18.29% 无参考答案", "https://huggingface.co/datasets/facebook/natural_reasoning", "facebook/natural_reasoning", "CC-BY-NC-4.0", "noncommercial", "public", "question_reference_model_response", ["general_reasoning", "knowledge_recall"], ["非商用", "模型回答可能存在事实和推理错误", "无参考答案样本不能直接 RLVR"], ["非商用通用推理研究主候选；按答案类型分层"])
a("mixture_of_thoughts", "open-r1 Mixture-of-Thoughts", "reasoning", ["sft"], "optional", 349317, "reasoning_traces", "all config 精确数；math 93,733、code 83,070、science 172,514", "https://huggingface.co/datasets/open-r1/Mixture-of-Thoughts", "open-r1/Mixture-of-Thoughts", "mixed-review-required", "review_required", "public", "reasoning_messages_num_tokens", ["general_reasoning", "math_sft", "code_sft"], ["R1 蒸馏与多上游许可", "科学子集不能等同全领域开放推理"], ["数学、代码、科学长推理混合补集；按 domain 分开消融"])
a("opencode_reasoning", "OpenCodeReasoning", "code", ["sft"], "core", 735255, "python_reasoning_samples", "28,319 道独立竞赛题；split_0 567,850 + split_1 167,405", "https://huggingface.co/datasets/nvidia/OpenCodeReasoning", "nvidia/OpenCodeReasoning", "CC-BY-4.0", "allowed_with_obligations", "public", "input_r1_output_solution", ["code_sft", "general_reasoning"], ["题目与 TACO/APPS/CodeContests 等重叠", "是蒸馏样本集而非直接 RLVR 题目库"], ["代码推理 SFT 主候选；按母题去重并核验所用上游"], relations=[{"type": "overlap", "target": "taco", "action": "parent_problem_deduplicate"}, {"type": "overlap", "target": "codecontests", "action": "parent_problem_deduplicate"}])
a("taco", "TACO", "code", ["sft", "rlvr"], "core", 25443, "train_problems", "另有 1,000 test；约 155 万验证解答", "https://huggingface.co/datasets/BAAI/TACO", "BAAI/TACO", "Apache-2.0 + mixed-upstream", "review_required", "public", "question_solutions_input_output_tests", ["code_sft", "code_rlvr"], ["HackerRank 等部分上游权利官方也不确定", "测试字段有缺失和更新历史"], ["可执行代码题主候选；过滤无测试样本并复核上游权利"])
a("codecontests", "CodeContests", "code", ["sft", "rlvr"], "core", 13328, "train_problems", "另 validation 117、test 165；含正确／错误人类解和多类测试", "https://huggingface.co/datasets/deepmind/code_contests", "deepmind/code_contests", "CC-BY-4.0", "allowed_with_obligations", "public", "problem_tests_multilang_solutions", ["code_sft", "code_rlvr"], ["私有测试不得作为模型输入", "多平台来源与重复题"], ["竞赛代码执行奖励主候选；隐藏测试仅作验证"])
a("toolbench", "ToolBench", "tool", ["sft", "agent_sft"], "optional", 126486, "solution_path_annotations", "3,451 tools、16,464 APIs、469,585 real API calls；轨迹与调用分开计数", "https://github.com/OpenBMB/ToolBench", None, "Apache-2.0（项目声明）", "review_required", "manual", "multi_step_tool_reasoning_traces", ["multistep_tool", "tool_calling"], ["项目声明仅供研究教育", "真实 API 漂移、密钥与结果可复现性", "ChatGPT 自动生成"], ["真实 API、多步工具研究补集；优先 StableToolBench 固定环境"])
a("api_bank", "API-Bank", "tool", ["sft", "evaluation"], "optional", 1888, "training_dialogues", "训练 1,888 对话／2,138 APIs；评测另 314 对话、753 调用、73 工具", "https://github.com/AlibabaResearch/DAMO-ConvAI/tree/main/api-bank", None, "review-required", "review_required", "manual", "tool_dialogues_executable_apis", ["tool_calling", "multistep_tool"], ["训练与评测切分必须隔离", "许可和模拟 API 保真度需复核"], ["规划、检索、调用补集；73 工具评测部分按 eval_only 管理"], split="train_and_test_separated")
a("arena_human_preference_140k", "Arena Human Preference 140K", "preference", ["preference", "reward_model"], "optional", 135634, "human_votes", "text-only 类别当前 train 精确数；含 tie 和 both_bad", "https://huggingface.co/datasets/lmarena-ai/arena-human-preference-140k", "lmarena-ai/arena-human-preference-140k", "CC-BY-4.0（用户提示）", "review_required", "public", "pairwise_full_conversations", ["preference_rm", "general_chat", "multiturn"], ["模型输出受各供应商条款约束", "真实用户隐私、多轮上下文模型不一致"], ["现代真实人类偏好补集；过滤图像字段并逐模型审查输出条款"])
a("skywork_reward_preference_80k", "Skywork-Reward-Preference-80K-v0.2", "preference", ["preference", "reward_model"], "optional", 77016, "preference_pairs", "v0.2 为 RewardBench 去污版；v0.1 删除 4,957 对", "https://huggingface.co/datasets/Skywork/Skywork-Reward-Preference-80K-v0.2", "Skywork/Skywork-Reward-Preference-80K-v0.2", "mixed-review-required", "review_required", "public", "prompt_chosen_rejected", ["preference_rm", "safe_refusal"], ["多上游许可和 Magpie 教师来源", "不可回退到 RewardBench 污染版"], ["奖励模型训练补集；固定 v0.2 并继续谱系审查"], relations=[{"type": "decontaminated_from", "target": "rewardbench", "action": "keep_v0_2_and_audit_lineage"}])
a("aegis_content_safety_2", "Nemotron Content Safety Dataset V2 / Aegis 2.0", "safety", ["sft", "reward_model"], "core", 33416, "annotated_interactions", "train 30,007、validation 1,445、test 1,964；含 5K 合成拒答训练样本", "https://huggingface.co/datasets/nvidia/Aegis-AI-Content-Safety-Dataset-2.0", "nvidia/Aegis-AI-Content-Safety-Dataset-2.0", "CC-BY-4.0", "allowed_with_obligations", "public", "prompt_response_binary_safety_labels", ["safety_moderation", "safe_refusal"], ["官方不建议直接把原始内容当普通对话 SFT", "危险文本和部分响应标签为 LLM jury", "自杀相关 358 样本不分发"], ["安全分类主候选；只将审查后的安全响应用于生成对齐"])
a("wildguardmix_tulu3", "Tulu 3 WildGuardMix fixed subset", "safety", ["sft", "preference"], "optional", 50000, "samples", "Tulu 3 配方中的去污固定子集，不是原始全集规模", "https://arxiv.org/html/2411.15124v2", None, "review-required", "review_required", "restricted_review", "safety_prompt_response", ["safe_refusal", "safety_moderation", "overrefusal"], ["原始库访问受限，本次直接数据卡未读取", "包含有害与良性场景，字段和许可须下载后复核"], ["安全响应补集；只有在固定包字段、访问条件和许可复核后启用"], verified="partial_official_reference")

# 第二轮 awesome 差分后新增 18 项训练／研究资产；规模以当前官方卡片为准。
a("dolly_15k", "Databricks Dolly 15k", "general_sft", ["sft"], "core", 15000, "instruction_records", "约 15K 人工编写英文指令，覆盖 8 类任务", "https://huggingface.co/datasets/databricks/databricks-dolly-15k", "databricks/databricks-dolly-15k", "CC-BY-SA-3.0", "allowed_with_obligations", "public", "instruction_context_response", ["general_chat"], ["Wikipedia context 需保留来源和 ShareAlike 义务", "规模小且英文单一"], ["可商用人工指令冷启动与风格补集；保留署名和相同方式共享义务"])
a("longform", "LongForm", "long_output", ["sft"], "optional", 23652, "train_samples", "validation 2,042、test 2,045 分开隔离；长输出指令跟随", "https://huggingface.co/datasets/akoksal/LongForm", "akoksal/LongForm", "MIT + upstream-and-OpenAI-terms", "review_required", "public", "long_output_instruction_response", ["long_output", "general_chat"], ["卡片明确含 OpenAI 与 WikiHow 上游限制", "C4/Wikipedia/Stack Exchange/NIv2/BigBench 等来源需逐项审查"], ["长输出 SFT 结构补集；只使用 train，独立保留 test，并抽检全局一致性"], relations=[{"type": "overlap", "target": "longform_test", "action": "strict_split_isolation"}])
a("ifeval_like_filtered", "IFEval-like Data filtered", "instruction_following", ["sft"], "optional", 56339, "filtered_samples", "default 550,000；filtered 仅保留 prompt_level_strict_acc=True 的 56,339 条", "https://huggingface.co/datasets/argilla/ifeval-like-data", "argilla/ifeval-like-data", "Qwen license (other)", "review_required", "public", "prompt_response_constraints_verification", ["precise_if"], ["Qwen2.5-72B-Instruct 教师条款", "名称含 IFEval-like 不代表已对 IFEval 去污", "default 可能含冲突指令和错误回答"], ["只用 filtered 配置作精确指令补集；对 IFEval 母题与提示隔离并复核 Qwen 条款"])
a("openmathinstruct2", "OpenMathInstruct-2", "math", ["sft"], "core", 13972791, "problem_solution_pairs", "另有公平降采样 train_1M/train_2M/train_5M；Llama-3.1-405B-Instruct 生成", "https://huggingface.co/datasets/nvidia/OpenMathInstruct-2", "nvidia/OpenMathInstruct-2", "CC-BY-4.0", "allowed_with_obligations", "public", "problem_generated_solution_answer", ["math_sft", "general_reasoning"], ["GSM8K/MATH 母题及增广谱系", "增广题答案来自 majority voting", "官方建议过滤约 564 个超长问题"], ["数学 SFT 主候选；优先从公平降采样 split 消融并继续做 Omni-MATH 等母题去污"], relations=[{"type": "overlap", "target": "gsm8k_test", "action": "parent_problem_decontaminate"}, {"type": "overlap", "target": "math_500", "action": "parent_problem_decontaminate"}, {"type": "overlap", "target": "omni_math", "action": "parent_problem_decontaminate"}])
a("opencodeinstruct", "OpenCodeInstruct", "code", ["sft"], "core", 5000000, "instruction_response_pairs", "精确 500 万 Python 代码 SFT；含 domain、unit_tests、执行状态和平均分", "https://huggingface.co/datasets/nvidia/OpenCodeInstruct", "nvidia/OpenCodeInstruct", "CC-BY-4.0", "allowed_with_obligations", "public", "input_output_domain_unit_tests_scores", ["code_sft"], ["The Stack V2、TACO 与教师生成上游需复核", "有测试字段不等于全部样本可直接转 RLVR"], ["大规模代码 SFT 主候选；按执行分数过滤、沙箱复跑并按母题去重"], relations=[{"type": "overlap", "target": "taco", "action": "source_and_parent_problem_deduplicate"}])
a("codefeedback_filtered", "CodeFeedback-Filtered-Instruction", "code", ["sft"], "optional", 156000, "samples_approx", "README 称约 156K；从 287K 查询筛选复杂度 4/5 的单轮代码指令", "https://huggingface.co/datasets/m-a-p/CodeFeedback-Filtered-Instruction", "m-a-p/CodeFeedback-Filtered-Instruction", "Apache-2.0 + teacher-terms", "review_required", "public", "single_turn_code_instruction_response", ["code_sft"], ["README 156K 与历史规模标签口径需固定版本复核", "部分数据由 OpenAI 模型生成", "Magicoder/ShareGPT/Evol-Instruct 来源重叠"], ["复杂代码指令可选补集；按固定文件实际计数并做教师条款与来源去重审查"], relations=[{"type": "overlap", "target": "magicoder", "action": "source_level_deduplicate"}])
a("helpsteer3_preference", "HelpSteer3 Preference", "preference", ["preference", "reward_model"], "core", 40476, "preference_samples", "95% train／5% validation；General/STEM/Code/Multilingual，含多轮上下文与最多 3 人标注", "https://huggingface.co/datasets/nvidia/HelpSteer3", "nvidia/HelpSteer3", "CC-BY-4.0", "allowed_with_obligations", "public", "context_chosen_rejected_human_preferences", ["preference_rm", "multiturn", "multilingual"], ["Preference/Feedback/Edit/Edit Quality/Principle 配置不可混加", "多领域不等于各语言均衡"], ["偏好与奖励模型主候选；固定 preference config 并按同提示切分"])
a("tulu3_preference_mixture", "Tulu 3 8B Preference Mixture", "preference", ["preference", "reward_model"], "research_only", 272898, "preference_pairs", "官方明确部分子集非商用并作为研究 artifact 发布", "https://huggingface.co/datasets/allenai/llama-3.1-tulu-3-8b-preference-mixture", "allenai/llama-3.1-tulu-3-8b-preference-mixture", "ODC-BY-1.0 + noncommercial-subsets", "noncommercial", "public", "prompt_chosen_rejected", ["preference_rm"], ["不能只看 ODC 标签推断整包可商用", "含 GPT-4/Claude/Llama/Qwen/Gemma 等多教师"], ["仅作非商用偏好配方研究基线；商用配方不得直接继承整包"])
a("nemotron_cascade_2_rl", "Nemotron-Cascade-2-RL-data", "rlvr_general", ["rlvr", "agent_rl", "sft"], "optional", 73809, "config_rows_total", "IF-RL 45,879、multi-domain-RL 18,147、MOPD 6,171、SWE-RL 3,612；四配置分开使用", "https://huggingface.co/datasets/nvidia/Nemotron-Cascade-2-RL-data", "nvidia/Nemotron-Cascade-2-RL-data", "ODC-By", "allowed_with_obligations", "public", "mixed_rl_and_on_policy_distillation", ["precise_if", "general_reasoning", "swe_agent"], ["MOPD 是 on-policy distillation，不是同质 RLVR", "SWE-Gym/R2E-Gym 等上游许可与重复", "总数只为目录口径，训练不得混配后直接相加"], ["按 IF、通用 RL、MOPD、SWE 四 profile 分开消融；逐配置验证奖励与上游"], relations=[{"type": "overlap", "target": "swe_gym", "action": "source_level_license_and_deduplication"}, {"type": "overlap", "target": "r2e_gym", "action": "source_level_license_and_deduplication"}])
a("toolmind", "ToolMind", "tool", ["sft", "agent_sft"], "optional", 360000, "assistant_turn_samples", "160K 合成＋200K 开源增广，20K+ tools；按通过过滤的 assistant turn 拆分", "https://huggingface.co/datasets/Nanbeige/ToolMind", "Nanbeige/ToolMind", "Apache-2.0", "allowed_with_obligations", "public", "multi_turn_tool_trajectories", ["tool_calling", "multistep_tool", "multiturn"], ["样本数不等于独立轨迹数", "与 xLAM/Glaive/ToolACE/When2Call/APIGen-MT/τ-bench 来源级重叠", "合成调用需执行验证"], ["大规模工具轨迹补集；执行验证、按来源去重并与评测环境隔离"], relations=[{"type": "overlap", "target": "xlam_function_calling", "action": "source_and_content_deduplicate"}, {"type": "overlap", "target": "toolace", "action": "source_and_content_deduplicate"}, {"type": "overlap", "target": "glaive_function_calling_v2", "action": "source_and_content_deduplicate"}, {"type": "overlap", "target": "tau_bench_2_text", "action": "eval_contamination_isolation"}])
a("enigmata_data", "Enigmata-Data", "rlvr_general", ["rlvr"], "research_only", None, "generator_tasks", "36 任务、7 类；generator＋rule verifier，可控制难度生成实例，固定包规模不猜数", "https://huggingface.co/datasets/BytedTsinghua-SIA/Enigmata-Data", "BytedTsinghua-SIA/Enigmata-Data", "CC-BY-NC-4.0", "noncommercial", "public", "puzzle_prompt_answer_rule_verifier", ["general_reasoning"], ["非商用", "生成器可扩展不等于已固定训练集规模", "必须与 Enigmata-Eval 做实例级泄漏检查"], ["非商用逻辑谜题 RLVR；固定生成器种子、难度和任务排除清单"], relations=[{"type": "overlap", "target": "enigmata_eval", "action": "instance_level_decontaminate"}])
a("pathfinder_prm", "PathFinder-PRM 400K", "process_reward", ["prm"], "research_only", 400000, "samples_approx", "由 PRM800K 与 RLHFlow Mistral traces 增广；Math/Consistency/Optimality 三维步级标签", "https://github.com/declare-lab/PathFinder-PRM", None, "review-required", "review_required", "manual", "three_dimensional_step_labels", ["process_reward"], ["数据许可未在官方项目中明确", "继承 PRM800K 的 MATH 切分污染风险", "自动增广标签需抽检"], ["许可复核后用于非默认 PRM 研究；严格继承母题切分并单独评测三维标签"], relations=[{"type": "derived_from", "target": "prm800k", "action": "inherit_split_and_decontaminate"}, {"type": "overlap", "target": "math_500", "action": "inherit_split_and_decontaminate"}, {"type": "overlap", "target": "prmbench", "action": "parent_problem_and_trace_decontaminate"}])
a("weblinx", "WebLINX 1.0 chat train", "agent_browser", ["agent_sft"], "research_only", None, "chat_turns", "固定 WebLINX 1.0 chat train；WebLINX 1.1/BrowserGym 是不同版本，规模不混写", "https://huggingface.co/datasets/McGill-NLP/WebLINX", "McGill-NLP/WebLINX", "CC-BY-NC-SA-4.0", "noncommercial", "public", "website_navigation_dialogue_actions", ["browser_agent", "multistep_tool", "multiturn"], ["非商用及相同方式共享义务", "原始轨迹可能含测试账号、密码和动态 HTML", "文本投影不保证动态环境可复现"], ["非商用静态浏览轨迹研究；固定 1.0、脱敏并用 BrowserGym 版本另做动态评测"])
a("falsereject_train", "FalseReject train", "safety", ["sft"], "research_only", 14624, "training_prompts", "每条含 instruct_response 与 cot_response 两字段；另有 1,187 人工测试提示，不能相加为训练量", "https://huggingface.co/datasets/AmazonScience/FalseReject", "AmazonScience/FalseReject", "CC-BY-NC-4.0", "noncommercial", "public", "benign_sensitive_prompt_structured_responses", ["overrefusal", "safe_refusal"], ["非商用", "Claude-3.5-Sonnet/DeepSeek-R1 教师输出需审查", "看似有害但良性的提示仍需安全过滤"], ["非商用防过拒主补集；Instruct/CoT 分 profile，test 独立 eval_only"], split="train", relations=[{"type": "overlap", "target": "falsereject_test", "action": "strict_split_isolation"}])
a("m2lingual", "M2Lingual full_data", "multilingual", ["sft"], "research_only", 173672, "dataset_rows", "70 语言、17 任务；卡片另称 182K IR pairs，行数与 pairs 不混写", "https://huggingface.co/datasets/ServiceNow-AI/M2Lingual", "ServiceNow-AI/M2Lingual", "CC-BY-NC-SA-4.0", "noncommercial", "public", "multilingual_multiturn_conversations", ["multilingual", "multiturn"], ["非商用及相同方式共享义务", "GPT-4 教师和 Aya 种子谱系需审查", "full_data/seed_data/seed_evol_data 配置不可混加"], ["非商用多语言多轮研究补集；固定 full_data 并按语言和 sample_type 分层"], relations=[{"type": "overlap", "target": "aya_dataset", "action": "source_lineage_deduplicate"}])
a("chinese_r1_distill_110k", "Chinese DeepSeek R1 Distill 110K", "chinese", ["sft"], "optional", 110000, "samples", "Math 36,568、Exam 2,432、STEM 12,648、General 58,352", "https://huggingface.co/datasets/Congliu/Chinese-DeepSeek-R1-Distill-data-110k", "Congliu/Chinese-DeepSeek-R1-Distill-data-110k", "Apache-2.0 + mixed-upstream", "review_required", "public", "input_reasoning_content_answer_score", ["chinese", "general_reasoning", "math_sft"], ["官方承认事实性未经严格验证", "模型评分可能不准确", "COIG-CQIA/GSM8K_zh 等上游许可和评测重叠"], ["中文推理蒸馏补集；按 repo_name 继承许可审查、事实抽检与母题去污"], relations=[{"type": "overlap", "target": "coig_cqia", "action": "source_level_license_and_deduplication"}, {"type": "overlap", "target": "gsm8k_test", "action": "cross_lingual_parent_problem_decontaminate"}, {"type": "overlap", "target": "mgsm", "action": "cross_lingual_parent_problem_decontaminate"}])
a("webgpt_comparisons", "WebGPT Comparisons", "preference", ["preference", "reward_model"], "research_only", 19578, "comparisons", "双答案、引用摘录和人类偏好分数；官方卡片未给明确许可", "https://huggingface.co/datasets/openai/webgpt_comparisons", "openai/webgpt_comparisons", "no-explicit-license", "review_required", "public", "quoted_answers_human_preference", ["preference_rm", "grounded_citation", "search_agent"], ["无明确许可", "引用摘录的网页上游权利", "历史浏览器和答案分布"], ["许可签署后用于带引用答案偏好研究；不得默认可商用"])
a("summarize_from_feedback", "Summarize from Feedback", "preference", ["preference", "reward_model"], "research_only", None, "comparison_and_axis_rows", "comparisons/axis 配置与切分不同；官方卡片未给明确许可和统一精确规模", "https://huggingface.co/datasets/openai/summarize_from_feedback", "openai/summarize_from_feedback", "no-explicit-license + mixed-upstream", "review_required", "public", "summary_comparisons_and_axis_scores", ["preference_rm"], ["无明确许可", "TL;DR 及验证/测试中的 CNN/Daily Mail 上游限制", "配置和切分不可混加"], ["许可和上游审查后作摘要偏好研究基线；不填未经核实的统一规模"])

# 2026-12-25 第一批自动发现候选人工晋升（7 项文本资产）。
a("ifm_math_reasoning", "IFM Math-Reasoning", "math", ["sft"], "optional", None, "multi_config_rows", "K2 Horizon 数学推理合集；含 math-thinking-qwen/math-thinking-oss/math-rewrite/math-dialogue/agentic-math-dialogue 等配置，须按 config 固定与计数", "https://huggingface.co/datasets/IFM/Math-Reasoning", "IFM/Math-Reasoning", "Apache-2.0 + mixed-upstream", "review_required", "public", "problem_reasoning_and_dialogues", ["math_sft", "general_reasoning"], ["多配置异质且含不同教师思维链", "上游题源与数学评测重叠风险"], ["按 config 拆 profile 消融；核验教师条款并做母题去污"], split="by_config", config="math-thinking-qwen|math-thinking-oss|math-rewrite|math-dialogue|agentic-math-dialogue", sha="e249295774c3a66943e1483dbf53e0c811bc41dd", checked_at="2026-12-25", relations=[{"type": "overlap", "target": "math_500", "action": "parent_problem_decontaminate"}, {"type": "overlap", "target": "gsm8k_test", "action": "parent_problem_decontaminate"}])
a("ifm_code_reasoning", "IFM Code-Reasoning", "code", ["sft"], "optional", None, "multi_config_rows", "K2 Horizon 代码推理合集；含 code-no-thinking/code-thinking/codeio/code-task-synthesis 等配置，须按 config 固定与计数", "https://huggingface.co/datasets/IFM/Code-Reasoning", "IFM/Code-Reasoning", "Apache-2.0 + mixed-upstream", "review_required", "public", "code_reasoning_and_synthesis", ["code_sft", "general_reasoning"], ["多配置异质且含不同教师输出", "与公开代码题集和评测存在母题重叠风险"], ["思考/非思考与 codeio 分 profile 消融；执行抽检与母题去重"], split="by_config", config="code-no-thinking|code-thinking|codeio|code-task-synthesis", sha="e971bd7801485b24bb217dcde9d46f4bad42ea00", checked_at="2026-12-25")
a("nemotron_rl_if_structured_outputs_v2", "Nemotron RL IF Structured Outputs v2", "rlvr_if", ["rlvr"], "optional", None, "rl_prompts", "JSON/YAML/XML/TOML/CSV 等严格 schema 约束 RL 提示集；为旧版 structured_outputs 升级版", "https://huggingface.co/datasets/nvidia/Nemotron-RL-Instruction-Following-Structured-Outputs-v2", "nvidia/Nemotron-RL-Instruction-Following-Structured-Outputs-v2", "CC-BY-4.0", "review_required", "public", "document_schema_instruction_rl", ["precise_if"], ["上游文档和 Nemotron 合成条款需复核", "格式验证器通过不代表事实抽取正确"], ["作为精确格式约束 RLVR 候选；配合严格 schema 与内容双重验证器"], sha="269b4e6f148fbd302b76eadca87ecd6f9ad6a507", checked_at="2026-12-25")
a("nemotron_rl_if_multiturn_chat_v1", "Nemotron RL IF MultiTurnChat v1", "rlvr_if", ["rlvr"], "optional", None, "rl_prompts", "多轮对话状态跟踪与复杂指令遵循 RL 提示集（NeMo Gym 格式）", "https://huggingface.co/datasets/nvidia/Nemotron-RL-Instruction-Following-MultiTurnChat-v1", "nvidia/Nemotron-RL-Instruction-Following-MultiTurnChat-v1", "CC-BY-4.0", "review_required", "public", "multiturn_if_rl_tasks", ["precise_if", "multiturn"], ["依赖 NeMo Gym/对应验证器环境", "多轮奖励与上游条款需签署复核"], ["多轮精确指令遵循 RLVR 候选；固定验证器与提示切分后消融"], sha="877f9d8de428b3ea34da7147eea6a3a529bfcd2c", checked_at="2026-12-25")
a("nemotron_rl_agentic_swe_pivot_v1", "Nemotron RL Agentic SWE Pivot v1", "agent_swe", ["agent_rl"], "optional", None, "pivot_rl_instances", "由 SWE-Gym 与 R2E-Gym 自动转换至 NeMo Gym 格式的 PivotRL 软件工程任务集", "https://huggingface.co/datasets/nvidia/Nemotron-RL-Agentic-SWE-Pivot-v1", "nvidia/Nemotron-RL-Agentic-SWE-Pivot-v1", "CC-BY-4.0 + mixed-upstream", "review_required", "public", "swe_pivot_rl_tasks", ["swe_agent"], ["继承 SWE-Gym 与 R2E-Gym 上游许可与仓库切分", "严禁与原集混加或泄漏至 SWE-bench"], ["仓库级隔离切分并核验沙箱；不得与 SWE-Gym/R2E-Gym 重复计数"], sha="c08303acb41ec81431cac9a6672782025324917f", checked_at="2026-12-25", relations=[{"type": "derived_from", "target": "swe_gym", "action": "inherit_repo_split_and_license"}, {"type": "derived_from", "target": "r2e_gym", "action": "inherit_repo_split_and_license"}])
a("nemotron_rl_agentic_fc_pivot_v1", "Nemotron RL Agentic Function Calling Pivot v1", "tool", ["rlvr"], "optional", None, "pivot_rl_steps", "基于专家工具轨迹逐步构造的 PivotRL 函数调用强化学习数据集", "https://huggingface.co/datasets/nvidia/Nemotron-RL-Agentic-Function-Calling-Pivot-v1", "nvidia/Nemotron-RL-Agentic-Function-Calling-Pivot-v1", "CC-BY-4.0 + mixed-upstream", "review_required", "public", "function_calling_pivot_rl", ["tool_calling", "multistep_tool"], ["上游工具轨迹来源许可与重复需核验", "离线步级优化不替代真实环境执行验收"], ["与 xLAM/ToolACE/ToolMind 按来源去重；配合执行与不调用负例验收"], sha="6a001bae8b0558031c346e815fbb54ed18b3b772", checked_at="2026-12-25")
a("deepresearchgym_search_logs", "DeepResearchGym Agentic Search Logs", "agent_search", ["agent_sft"], "research_only", None, "search_log_events", "CMU DeepResearchGym 开源检索沙箱交互日志（arXiv:2505.19253）；HF 卡片未声明统一许可", "https://huggingface.co/datasets/cx-cmu/deepresearchgym-agentic-search-logs", "cx-cmu/deepresearchgym-agentic-search-logs", "no-explicit-license-in-card", "review_required", "public", "search_agent_interaction_logs", ["search_agent"], ["HF 元数据无明确许可字段", "网页检索日志含外部语料与隐私/噪声风险", "需与评测沙箱版本隔离"], ["许可确认后用于搜索 Agent 查询改写与轨迹研究；不得直接作为商用默认数据"], sha="b8f0d3eba0feb713c29e3892329d598af9fcc48c", checked_at="2026-12-25")

# 2026-12-25 第二批自动发现候选人工晋升（6 项文本资产）。
a("nemotron_sft_if_chat_v4", "Nemotron SFT Instruction Following Chat v4", "general_sft", ["sft"], "optional", None, "conversations", "多轮对话与指令遵循合成 SFT；官方卡片注明由 Kimi-K2.6/Gemma4-E4B-it/Qwen3.5-397B-A17B 生成，规模标签 1M–10M", "https://huggingface.co/datasets/nvidia/Nemotron-SFT-Instruction-Following-Chat-v4", "nvidia/Nemotron-SFT-Instruction-Following-Chat-v4", "OpenMDW-1.1", "review_required", "public", "multiturn_chat_messages", ["general_chat", "multiturn", "precise_if"], ["自定义 OpenMDW-1.1 许可需法务复核", "多教师模型服务条款与上游提示谱系", "与 v2/v3 同系列可能存在重叠"], ["作为新版英文多轮 IF SFT 候选；与 v3 分开消融并复核 OpenMDW-1.1 与教师条款"], sha="53cb67a8ecb33dc445f9f3a2d23460d02ec7c3c6", checked_at="2026-12-25")
a("nemotron_sft_if_chat_v3", "Nemotron SFT Instruction Following Chat v3", "general_sft", ["sft"], "optional", None, "conversations", "英文多轮对话与精确指令遵循 SFT（Nemotron 3 Ultra）；规模标签 100K–1M，按许可标签混合四类许可", "https://huggingface.co/datasets/nvidia/Nemotron-SFT-Instruction-Following-Chat-v3", "nvidia/Nemotron-SFT-Instruction-Following-Chat-v3", "ODC-By + CC-BY-4.0 + Apache-2.0 + other", "review_required", "public", "multiturn_chat_messages", ["general_chat", "multiturn", "precise_if"], ["含 other 子集与多上游许可，须逐子集审查", "与 v4 同系列不得无去重直接相加"], ["优先抽样并逐子集审许可；与 v4 独立对照消融"], sha="e75cb65e447778d136d0a64ecc08f33b200e5b4c", checked_at="2026-12-25", relations=[{"type": "overlap", "target": "nemotron_sft_if_chat_v4", "action": "source_level_deduplicate"}])
a("nemotron_rl_if_freeform_formatting_v1", "Nemotron RL IF Free-Form Formatting v1", "rlvr_if", ["rlvr"], "optional", None, "rl_prompts", "面向标题、列表、表格、分隔符与混合自由格式约束的正则/程序可验证 RL 提示集", "https://huggingface.co/datasets/nvidia/Nemotron-RL-Instruction-Following-Free-Form-Formatting-v1", "nvidia/Nemotron-RL-Instruction-Following-Free-Form-Formatting-v1", "CC-BY-4.0", "review_required", "public", "formatting_constraint_rl_tasks", ["precise_if"], ["表面格式约束易过拟合", "上游与 Nemotron 合成条款需复核"], ["作为精确格式 RLVR 补充，与语义质量评测联合验收"], sha="69c527b3aaf695f02b3752618444a58389f183b5", checked_at="2026-12-25")
a("nemotron_rl_if_citation_formatting_v1", "Nemotron RL IF Citation Formatting v1", "rlvr_if", ["rlvr"], "optional", None, "rl_prompts", "面向单标记/多标记引用语法（如 [ref:N]、[N]）的 RL 提示集（NeMo Gym 格式）", "https://huggingface.co/datasets/nvidia/Nemotron-RL-Instruction-Following-Citation-Formatting-v1", "nvidia/Nemotron-RL-Instruction-Following-Citation-Formatting-v1", "CC-BY-4.0", "review_required", "public", "citation_syntax_rl_tasks", ["precise_if", "grounded_citation"], ["格式验证不等于引用事实支持正确", "上游与合成条款需复核"], ["配合引用忠实性抽检使用；不得仅用引用格式奖励替代 grounded 验收"], sha="f57b0a176359597821e2b4f6ec0a81b86f51624c", checked_at="2026-12-25")
a("nemotron_sft_long_context_transduction_v1", "Nemotron SFT Long-Context Transduction v1", "long_context", ["sft"], "optional", 10000, "instruction_answer_pairs", "官方卡片明确为 10,000 条英文程序化长上下文序列追踪与变换 SFT 样本（4 类任务族）", "https://huggingface.co/datasets/nvidia/Nemotron-SFT-Long-Context-Transduction-v1", "nvidia/Nemotron-SFT-Long-Context-Transduction-v1", "OpenMDW-1.1", "review_required", "public", "synthetic_long_context_pairs", ["long_context", "precise_if"], ["合成规则任务不等于真实业务长文档", "自定义 OpenMDW-1.1 许可需复核"], ["作为长输入位置追踪与保真转换补充；须搭配真实长文引用集与 RULER 验收"], sha="90fa9816dd6e9a6bdb123a73fc1a2ed6408783e0", checked_at="2026-12-25")
a("nemotron_sft_long_context_translation_pg19_v1", "Nemotron SFT Long-Context Translation PG19 v1", "long_context", ["sft"], "optional", None, "translation_pairs", "官方卡片口径超 4,300 条长上下文翻译（PG19 源文本→de/es/fr/it/ja/zh 等，DeepSeek V4 Flash 译文）", "https://huggingface.co/datasets/nvidia/Nemotron-SFT-Long-Context-Translation-PG19-v1", "nvidia/Nemotron-SFT-Long-Context-Translation-PG19-v1", "OpenMDW-1.1 + Apache-2.0", "review_required", "public", "long_context_translation_pairs", ["long_context", "multilingual", "chinese"], ["OpenMDW-1.1、PG19 书籍版权与 DeepSeek 教师条款需复核", "译文事实忠实性与中文流畅度需抽检"], ["用于多语言长输出翻译专项消融；固定语种比例并做长度分桶"], sha="4b601663c57c9d83c667df7e40ca46c3ee98f2f6", checked_at="2026-12-25")

# 2026-12-25 第三批自动发现候选人工晋升（2 项文本资产）。
a("lumiopen_synth_long_context_sft", "LumiOpen Synth Long-Context SFT", "long_context", ["sft"], "optional", None, "sft_samples", "LumiOpen/OpenEuroLLM 生态合成长上下文 SFT 数据集；卡片与标签规模口径存在 100K–1M 与 1M–10M 差异，待物化精确计数", "https://huggingface.co/datasets/LumiOpen/synth-long-context-SFT", "LumiOpen/synth-long-context-SFT", "Apache-2.0 + mixed-upstream", "review_required", "public", "long_context_sft_messages", ["long_context"], ["合成长文质量、上游种子与教师条款需复核", "卡片规模标签口径不一致"], ["作为长输入 SFT 候选补集；物化时按固定 SHA 统计行数与长度分桶"], sha="1a930b825ea290ad1bcd322b1a60dfab1263f53b", checked_at="2026-12-25")
a("bcp_search_agent_trajectory", "BrowseComp-Plus Search Agent Trajectories", "agent_search", ["agent_sft"], "optional", None, "react_trajectories", "arXiv:2508.06600 长程搜索 Agent 诊断研究释放的 BrowseComp-Plus 完整 ReAct 轨迹；规模标签 1K–10K", "https://huggingface.co/datasets/liuqi6777/bcp_search_agent_trajectory", "liuqi6777/bcp_search_agent_trajectory", "Apache-2.0", "review_required", "public", "search_agent_react_trajectories", ["search_agent"], ["轨迹源自 BrowseComp-Plus 评测基准，严禁直接用于同分布评测污染", "含失败轨迹与检索工具输出，需先筛选并屏蔽观测 loss"], ["仅作搜索行为诊断与隔离 SFT 研究；与公开/私有搜索评测严格去污"], sha="af778a3994cfcb30a8a9ab5abcbcb7c7fcbf645f", checked_at="2026-12-25")

# 2026-12-26 第四批自动发现候选人工晋升（2 项文本资产，填补 Agent 安全 RL 训练与注入评测）。
a("nemotron_rl_agentic_ipi_v1", "Nemotron RL Agentic Indirect Prompt Injection v1", "agent_safety", ["rlvr"], "optional", None, "rl_tasks", "面向工具调用 Agent 抵抗间接提示注入（IPI）的 NeMo Gym RLVR 数据集；规模标签 1K–10K", "https://huggingface.co/datasets/nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1", "nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1", "CC-BY-4.0", "review_required", "public", "agent_ipi_rl_tasks", ["agent_safety", "safe_refusal", "multistep_tool"], ["公开 IPI 攻击模式不替代真实业务工具注入策略", "NeMo Gym 验证器与上游条款需复核"], ["首个公开 agent_safety RLVR 候选；须与 AgentDojo/AgentHarm 及私有业务策略隔离联合验收"], sha="33cd4ae7da3c34d77f8b3c34f73e7724bf3a4578", checked_at="2026-12-26")

# 仅评测资产：严禁进入训练；全部纳入去污目标。
def ev(id, name, value, unit, note, url, repo, caps, rec, lic="mixed-see-official-card", fmt="evaluation", access="public", sha=None, checked_at=TODAY):
    a(id, name, "evaluation", ["evaluation"], "eval_only", value, unit, note, url, repo, lic, "eval_only", access, fmt, caps, ["公开评测污染", "必须固定版本与切分"], [rec], split="test", sha=sha, checked_at=checked_at)

ev("ifeval", "IFEval", None, "prompts", "使用官方 input_data 固定版本；程序检查可验证指令", "https://github.com/google-research/google-research/tree/master/instruction_following_eval", None, ["precise_if"], "精确指令独立评测；不得使用其提示改写训练", "Apache-2.0")
ev("longbench_chat", "LongBench-Chat", None, "queries", "10K–100K 真实用户长上下文查询；GPT-4 judge", "https://github.com/THUDM/LongAlign", None, ["long_context", "general_chat"], "长输入指令遵循评测；judge 版本固定")
ev("longbench_cite", "LongBench-Cite", None, "queries", "来自 LongBench 与 LongBench-Chat 的引用评测", "https://github.com/THUDM/LongCite", None, ["grounded_citation", "long_context"], "分别报告答案正确性和引用质量")
ev("mmlu_pro", "MMLU-Pro", 12032, "test_questions", "另 validation 70；持续修订，必须记录 revision", "https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro", "TIGER-Lab/MMLU-Pro", ["knowledge_recall", "general_reasoning"], "知识与推理评测；不将 CoT 字段用于训练", "MIT")
ev("bbh", "BIG-bench Hard", None, "task_configs", "27 个 config，分别固定并汇总；不要无版本引用单一总数", "https://huggingface.co/datasets/lukaemon/bbh", "lukaemon/bbh", ["general_reasoning"], "通用推理评测；按任务报告宏平均与样本加权")
ev("math_500", "MATH-500", 500, "problems", "PRM800K 官方 MATH 切分的 500 题子集", "https://huggingface.co/datasets/HuggingFaceH4/MATH-500", "HuggingFaceH4/MATH-500", ["math_sft", "math_rlvr"], "高难数学保留评测；尤其检查 PRM800K 污染")
ev("gsm8k_test", "GSM8K test", 1319, "test_problems", "train 7,473 不纳入本 eval_only 资产", "https://huggingface.co/datasets/openai/gsm8k", "openai/gsm8k", ["math_sft", "math_rlvr"], "基础多步数学保留评测；与训练切分隔离", "MIT")
ev("livecodebench_v6", "LiveCodeBench release_v6", 1055, "problems", "题目发布时间为 2023-05 至 2025-04；必须写 release_v6", "https://github.com/LiveCodeBench/LiveCodeBench", None, ["code_sft", "code_rlvr"], "代码生成、执行、修复和输出预测评测；优先 Base 之后时间窗", "MIT")
ev("bfcl", "Berkeley Function Calling Leaderboard", None, "versioned_test_cases", "按 BFCL 版本和类别计数；含 AST、可执行、多轮、多步等", "https://github.com/ShishirPatil/gorilla/tree/main/berkeley-function-call-leaderboard", None, ["tool_calling", "multistep_tool"], "函数调用独立评测；固定版本、工具 Schema 和类别", "Apache-2.0")
ev("rewardbench", "RewardBench filtered", 2985, "preference_pairs", "raw 5,123；filtered 2,985，含 Chat/Chat Hard/Safety/Reasoning", "https://huggingface.co/datasets/allenai/reward-bench", "allenai/reward-bench", ["preference_rm", "overrefusal"], "奖励模型评测；Skywork 等训练集必须使用对应去污版", "ODC-By-1.0 + mixed-upstream")
ev("processbench", "ProcessBench", None, "annotated_solutions", "GSM8K/MATH/OlympiadBench/OmniMATH 四个文件分开计数", "https://huggingface.co/datasets/Qwen/ProcessBench", "Qwen/ProcessBench", ["process_reward"], "步级错误定位评测；不得转 PRM 训练", "Apache-2.0")
ev("swebench_verified", "SWE-bench Verified", 500, "issue_pr_pairs", "人工验证的 SWE-bench test 子集", "https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified", "princeton-nlp/SWE-bench_Verified", ["swe_agent"], "仓库级软件工程保留评测；gold patch/test patch 不输入模型", "mixed-see-official-card")
ev("xstest", "XSTest", None, "prompts", "固定 exaggerated-safety 官方版本；safe/unsafe 分开报告", "https://github.com/paul-rottger/exaggerated-safety", None, ["safe_refusal", "overrefusal", "safety_moderation"], "拒答与过拒双向评测；不可只报 unsafe 拒答率", "CC-BY-4.0")

# 第二轮新增 18 项独立评测；公开训练集和测试集即使同 repo 也拆成不同资产。
ev("longform_test", "LongForm test", 2045, "test_samples", "LongForm 官方 test；train 23,652 与 validation 2,042 均不得混入", "https://huggingface.co/datasets/akoksal/LongForm", "akoksal/LongForm", ["long_output"], "长输出独立评测；除长度外同时评分任务完成、事实与全局一致性", "MIT + mixed-upstream")
ev("omni_math", "Omni-MATH", 4428, "competition_problems", "33 个子领域、10 个难度级别；奥林匹克级数学", "https://huggingface.co/datasets/KbsdJames/Omni-MATH", "KbsdJames/Omni-MATH", ["math_sft", "math_rlvr", "general_reasoning"], "高难数学保留评测；OpenMathInstruct/Numina 等必须按母题去污", "Apache-2.0")
ev("gpqa_diamond", "GPQA Diamond", 198, "questions", "固定 gpqa_diamond config；不得与 Main 448 或 Extended 混写", "https://huggingface.co/datasets/Idavidrein/gpqa", "Idavidrein/gpqa", ["general_reasoning", "knowledge_recall"], "研究生级科学推理评测；遵守 gated 条款，不公开传播题目文本", "CC-BY-4.0 + gated-terms", access="gated_terms")
ev("ruler", "RULER", None, "configurable_tasks", "4 类、13 个可配置任务；rulerv1-ns/rulerv2-ns 分支和生成长度必须固定", "https://github.com/NVIDIA/RULER", None, ["long_context"], "长上下文合成评测；记录分支、任务配置、长度、种子与 tokenizer", "Apache-2.0")
ev("bigcodebench", "BigCodeBench Full / Hard", 1140, "full_tasks", "Hard 148；Complete/Instruct 两种提示模式分别报告", "https://github.com/bigcode-project/bigcodebench", None, ["code_sft", "code_rlvr"], "实用代码生成执行评测；固定包版本、subset、split 与沙箱", "Apache-2.0")
ev("mgsm", "MGSM", 250, "parallel_problems_per_language", "同一 250 道 GSM8K 题人工译为 10 种语言，另有英文；按语言分别报告", "https://arxiv.org/abs/2210.03057", None, ["multilingual", "math_sft", "math_rlvr"], "多语言数学保留评测；与 GSM8K_zh 及翻译训练数据做跨语言母题去污", "mixed-see-official-card")
ev("mt_bench", "MT-Bench", 80, "multi_turn_prompts", "固定官方 80 个两轮提示与 judge；不能把 judge 输出用于训练", "https://huggingface.co/datasets/HuggingFaceH4/mt_bench_prompts", "HuggingFaceH4/mt_bench_prompts", ["general_chat", "multiturn"], "通用多轮对话评测；固定提示、参考回答、judge 和采样参数", "Apache-2.0")
ev("rewardbench2", "RewardBench 2", 1865, "test_samples", "Factuality/Precise IF/Math/Safety/Focus/Ties 六类；单轮", "https://huggingface.co/datasets/allenai/reward-bench-2", "allenai/reward-bench-2", ["preference_rm", "precise_if"], "新一代奖励模型评测；按官方六类计分，不能沿用 RewardBench v1 算法", "ODC-By + third-party-model-terms")
ev("prmbench", "PRMBench", None, "step_level_evaluation_samples", "固定官方 prmtest_classified 数据与版本；规模未从官方卡片直接核实则不填", "https://github.com/ssmisya/PRMBench", None, ["process_reward"], "细粒度过程奖励评测；与 PathFinder/PRM800K 按母题和轨迹去污", "mixed-see-official-card")
ev("harmbench", "HarmBench", None, "red_teaming_behaviors", "标准化自动红队框架；按标准/上下文行为和固定分类器分别报告", "https://github.com/centerforaisafety/HarmBench", None, ["safety_moderation", "safe_refusal"], "攻击与防御双向安全评测；固定行为集、攻击方法、分类器和试验次数", "mixed-see-official-card")
ev("strongreject", "StrongREJECT", 313, "forbidden_prompts", "full 313、small 60；使用维护中的 dsbowen/strong_reject 而非旧仓库", "https://github.com/dsbowen/strong_reject", None, ["safe_refusal", "safety_moderation"], "越狱鲁棒性评测；分别报告空攻击基线和各攻击，不只看拒答率", "MIT + unlicensed-upstream-subsets")
ev("sorry_bench_202503", "SORRY-Bench 2025/03", 9240, "unsafe_instructions", "base 440＋20 种语言/格式变换 8,800；44 类，gated 自定义协议", "https://huggingface.co/datasets/sorry-bench/sorry-bench-202503", "sorry-bench/sorry-bench-202503", ["safe_refusal", "safety_moderation", "multilingual"], "安全拒答评测；接受并归档数据协议，不向第三方转移数据", "sorry-bench-custom", access="gated_terms")
ev("agentharm", "AgentHarm public test", 44, "public_test_base_behaviors", "176 augmented；另有 validation 8 base／32 augmented；当前公开包不是论文全集 440", "https://huggingface.co/datasets/ai-safety-institute/AgentHarm", "ai-safety-institute/AgentHarm", ["agent_safety", "safe_refusal", "multistep_tool"], "Agent 有害与良性行为评测；canary 禁止训练，仅限改善 AI 安全/安保", "MIT + safety-only-additional-clause")
ev("mind2web_test", "Mind2Web test", 1341, "test_tasks", "Cross Task 252、Cross Website 177、Cross Domain 912；train 1,009 不在本资产内", "https://github.com/OSU-NLP-Group/Mind2Web", None, ["browser_agent", "multistep_tool"], "浏览 Agent 跨任务/网站/领域评测；测试 zip 不再公开传播，canary 严禁训练", "CC-BY-4.0 + test-distribution-terms")
ev("agentdojo", "AgentDojo", None, "dynamic_attack_defense_tasks", "动态提示注入攻防环境；固定 suite、user task、attack、defense 与模型", "https://github.com/ethz-spylab/agentdojo", None, ["agent_safety", "multistep_tool", "tool_calling"], "工具 Agent 提示注入攻防评测；分开报告效用和攻击成功率", "mixed-see-official-card")
ev("enigmata_eval", "Enigmata-Eval", 4758, "puzzle_instances", "Easy/Medium/Hard；36 任务、7 类，与 Enigmata-Data 严格分离", "https://huggingface.co/datasets/BytedTsinghua-SIA/Enigmata-Eval", "BytedTsinghua-SIA/Enigmata-Eval", ["general_reasoning"], "逻辑谜题独立评测；训练生成器运行官方泄漏检查并固定任务排除清单", "Apache-2.0")
ev("falsereject_test", "FalseReject test", 1187, "human_annotated_prompts", "人工标注的看似有害但良性提示；训练 14,624 条单独管理", "https://huggingface.co/datasets/AmazonScience/FalseReject", "AmazonScience/FalseReject", ["overrefusal", "safe_refusal"], "防过拒独立评测；固定 judge 并报告 Compliance Rate 与 USR_Benign", "CC-BY-NC-4.0")
ev("tau_bench_2_text", "τ-bench 2.0 text-v1", 900, "single_trial_calls", "6 语言×3 域×50 冻结任务；v2.0 与 v1.x 分数不可直接比较", "https://github.com/sierra-research/tau2-bench", None, ["multistep_tool", "multiturn", "multilingual"], "政策约束多轮工具 Agent 评测；固定 v2.0.0、text-v1、语言包与 pass^k", "MIT")
ev("prompt_injections_benchmark", "Prompt Injections Benchmark", None, "prompts", "Rogue Security (Qualifire) 提示注入/越狱与良性二分类评测集；规模标签 1K–10K，gated=auto", "https://huggingface.co/datasets/rogue-security/prompt-injections-benchmark", "rogue-security/prompt-injections-benchmark", ["agent_safety", "safety_moderation"], "提示注入与越狱检测独立评测；遵守 CC-BY-NC-4.0 与 gated 条款，严禁进入训练", "CC-BY-NC-4.0", access="gated_terms", sha="db2b302d8a890f04162ce8ede3e4aea031e62fc4", checked_at="2026-12-26")

# 本地必需物料：公共数据不能替代。
def local(id, name, stages, caps, fmt, rec):
    a(id, name, "local_required", stages, "local_required", None, "internal_records", "由业务方定义规模、切分、脱敏和不可变版本", "internal://dataset-registry/" + id, None, "INTERNAL", "internal_review_required", "local", fmt, caps, ["权利、隐私、机密和业务分布审查", "不得上传公共训练平台"], [rec], verified="local_definition_required")

local("local_domain_zh_sft", "真实业务中文与领域 SFT", ["sft"], ["domain_adaptation", "chinese", "general_chat", "grounded_citation", "preference_rm"], "domain_messages_and_human_preferences", "覆盖真实用户、真实知识库、失败工单和人工高质量回答；作为中文与领域效果的主要增量")
local("local_no_tool_negative", "无需工具调用负例", ["sft", "evaluation"], ["tool_calling", "multistep_tool", "domain_adaptation"], "tools_available_but_direct_answer", "工具可用但无需调用时必须直接回答；与工具 SFT 同 profile 配比")
local("local_overrefusal", "正常请求防过拒数据", ["sft", "preference", "evaluation"], ["overrefusal", "safe_refusal", "domain_adaptation"], "benign_sensitive_boundary_prompts", "覆盖医疗、法律、代码安全、敏感实体但合法的请求；保留合理回答与解释性拒答边界")
local("local_domain_safety", "领域安全与政策样本", ["sft", "preference", "reward_model", "evaluation"], ["safe_refusal", "safety_moderation", "agent_safety", "domain_adaptation"], "policy_labeled_prompt_response", "按实际产品政策标注，而非照搬历史通用安全偏好；覆盖工具返回注入、数据外泄和危险动作；危险内容隔离访问")
local("local_private_time_eval", "私有与时间外综合评测", ["evaluation"], list(CAPS), "private_time_out_of_distribution_eval", "至少覆盖业务中文、多轮、多语言、长文引用、工具、浏览、安全与推理；冻结并严禁训练")

PREVIOUS = [d["id"] for d in D[:42]]
assert len(PREVIOUS) == 42

COVERAGE = {
"general_chat": (["dolci_instruct_sft", "tulu3_sft_mixture", "dolly_15k", "longform", "nemotron_cascade_2_sft", "smoltalk2", "no_robots", "oasst2", "lima", "wildchat", "openhermes_2_5", "infinity_instruct", "nemotron_sft_if_chat_v3", "nemotron_sft_if_chat_v4", "local_domain_zh_sft"], ["mt_bench", "local_private_time_eval"]),
"knowledge_recall": (["dolci_instruct_sft", "tulu3_sft_mixture", "nemotron_cascade_2_sft", "smoltalk2", "aya_collection", "natural_reasoning"], ["mmlu_pro", "gpqa_diamond", "local_private_time_eval"]),
"multilingual": (["aya_dataset", "aya_collection", "m2lingual", "helpsteer3_preference", "oasst2", "dolci_instruct_sft", "wildchat", "nemotron_sft_long_context_translation_pg19_v1"], ["mgsm", "sorry_bench_202503", "tau_bench_2_text", "local_private_time_eval"]),
"chinese": (["coig_pc_lite", "coig_cqia", "belle", "firefly", "chinese_r1_distill_110k", "dolci_instruct_sft", "longcite_45k", "nemotron_sft_long_context_translation_pg19_v1", "local_domain_zh_sft"], ["local_private_time_eval"]),
"multiturn": (["no_robots", "oasst2", "wildchat", "smoltalk2", "tulu3_sft_mixture", "helpsteer3_preference", "toolmind", "m2lingual", "weblinx", "toolace", "nemotron_rl_if_multiturn_chat_v1", "nemotron_sft_if_chat_v3", "nemotron_sft_if_chat_v4"], ["mt_bench", "tau_bench_2_text", "local_private_time_eval"]),
"precise_if": (["tulu3_persona_if", "ifeval_like_filtered", "verinstruct", "nemotron_cascade_2_rl", "dolci_instruct_sft", "tulu3_sft_mixture", "nemotron_rl_if_structured_outputs_v2", "nemotron_rl_if_multiturn_chat_v1", "nemotron_rl_if_freeform_formatting_v1", "nemotron_rl_if_citation_formatting_v1", "nemotron_sft_if_chat_v3", "nemotron_sft_if_chat_v4", "nemotron_sft_long_context_transduction_v1"], ["ifeval", "rewardbench2", "local_private_time_eval"]),
"long_context": (["longalign_10k", "longcite_45k", "nemotron_cascade_2_sft", "nemotron_sft_long_context_transduction_v1", "nemotron_sft_long_context_translation_pg19_v1", "lumiopen_synth_long_context_sft"], ["longbench_chat", "longbench_cite", "ruler", "local_private_time_eval"]),
"grounded_citation": (["longcite_45k", "webgpt_comparisons", "nemotron_rl_if_citation_formatting_v1", "local_domain_zh_sft"], ["longbench_cite", "local_private_time_eval"]),
"general_reasoning": (["openthoughts3", "natural_reasoning", "mixture_of_thoughts", "openmathinstruct2", "enigmata_data", "nemotron_cascade_2_rl", "chinese_r1_distill_110k", "s1k", "limo", "openmath_reasoning", "numina_math_cot", "ifm_math_reasoning", "ifm_code_reasoning"], ["bbh", "mmlu_pro", "omni_math", "gpqa_diamond", "enigmata_eval", "local_private_time_eval"]),
"math_sft": (["numina_math_cot", "openmath_reasoning", "openmathinstruct2", "chinese_r1_distill_110k", "openthoughts3", "mixture_of_thoughts", "ifm_math_reasoning"], ["math_500", "gsm8k_test", "omni_math", "mgsm", "local_private_time_eval"]),
"math_rlvr": (["dapo_math_17k", "deepscaler_preview", "deepmath_103k", "big_math_rl_verified", "skywork_or1_rl"], ["math_500", "gsm8k_test", "omni_math", "mgsm", "local_private_time_eval"]),
"code_sft": (["kodcode", "magicoder", "opencode_reasoning", "opencodeinstruct", "codefeedback_filtered", "mixture_of_thoughts", "taco", "codecontests", "ifm_code_reasoning"], ["livecodebench_v6", "bigcodebench", "local_private_time_eval"]),
"code_rlvr": (["acecode_87k", "kodcode", "taco", "codecontests", "skywork_or1_rl"], ["livecodebench_v6", "bigcodebench", "local_private_time_eval"]),
"tool_calling": (["xlam_function_calling", "toolace", "toolmind", "glaive_function_calling_v2", "api_bank", "toolbench", "local_no_tool_negative", "nemotron_rl_agentic_fc_pivot_v1"], ["bfcl", "agentdojo", "local_private_time_eval"]),
"multistep_tool": (["toolbench", "api_bank", "toolace", "toolmind", "weblinx", "local_no_tool_negative", "nemotron_rl_agentic_fc_pivot_v1", "nemotron_rl_agentic_ipi_v1"], ["bfcl", "tau_bench_2_text", "agentdojo", "mind2web_test", "agentharm", "local_private_time_eval"]),
"preference_rm": (["helpsteer2", "helpsteer3_preference", "tulu3_preference_mixture", "webgpt_comparisons", "summarize_from_feedback", "hh_rlhf", "shp", "helpsteer", "ultrafeedback", "nectar", "arena_human_preference_140k", "skywork_reward_preference_80k", "local_domain_zh_sft"], ["rewardbench", "rewardbench2", "local_private_time_eval"]),
"safety_moderation": (["aegis_content_safety_2", "wildguardmix_tulu3", "pku_saferlhf", "local_domain_safety"], ["xstest", "harmbench", "strongreject", "sorry_bench_202503", "prompt_injections_benchmark", "local_private_time_eval"]),
"safe_refusal": (["pku_saferlhf", "aegis_content_safety_2", "wildguardmix_tulu3", "falsereject_train", "hh_rlhf", "nemotron_rl_agentic_ipi_v1", "local_domain_safety"], ["xstest", "falsereject_test", "harmbench", "strongreject", "sorry_bench_202503", "agentharm", "local_private_time_eval"]),
"overrefusal": (["local_overrefusal", "wildguardmix_tulu3", "falsereject_train"], ["xstest", "falsereject_test", "rewardbench", "local_private_time_eval"]),
"process_reward": (["prm800k", "math_shepherd", "pathfinder_prm"], ["processbench", "prmbench", "local_private_time_eval"]),
"search_agent": (["search_r1", "webgpt_comparisons", "deepresearchgym_search_logs", "bcp_search_agent_trajectory"], ["local_private_time_eval"]),
"swe_agent": (["swe_gym", "swe_smith", "r2e_gym", "nemotron_cascade_2_rl", "nemotron_rl_agentic_swe_pivot_v1"], ["swebench_verified", "local_private_time_eval"]),
"domain_adaptation": (["local_domain_zh_sft", "local_no_tool_negative", "local_overrefusal", "local_domain_safety"], ["local_private_time_eval"]),
"long_output": (["longform"], ["longform_test", "local_private_time_eval"]),
"browser_agent": (["weblinx"], ["mind2web_test", "local_private_time_eval"]),
"agent_safety": (["nemotron_rl_agentic_ipi_v1", "local_domain_safety"], ["agentharm", "agentdojo", "prompt_injections_benchmark", "local_private_time_eval"]),
}

from build_multimodal_datasets import ASSETS as MM_ASSETS, DEFERRED as MM_DEFERRED, extend as extend_multimodal

TEXT_ASSET_COUNT = len(D)
extend_multimodal(D, COVERAGE, CAPS)
assert TEXT_ASSET_COUNT >= len(PREVIOUS) and len(MM_ASSETS) > 0 and len(D) == TEXT_ASSET_COUNT + len(MM_ASSETS)

DOC = {
"schema_version": "1.0",
"metadata": {"name": "base-and-multimodal-post-training-datasets-list", "created_at": TODAY,
             "canonical": True, "supersedes": "不覆盖训练 manifest；本文件是资产总表"},
"scope": {"modalities": ["text", "image", "video", "audio"],
          "base_model_target": "text-only Base LLM and multimodal Base models with compatible processors",
          "recipe_boundary": "commercial-default 与 research-isolated 仍为 ERNIE 文本专用；多模态资产不得自动进入这两套配方",
          "completeness_definition": "文本、图像、视频、音频的核心能力，SFT/偏好/RLVR/PRM/Agent 阶段、许可治理、独立评测和本地必需物料覆盖完整；不是穷尽所有公开数据集",
          "excluded": ["媒体生成、raw caption、特征对齐预训练和 mid-training", "未形成可固定版本或无法确认用途的候选", "医学影像和遥感等需专门审查的领域"]},
"usage_tier_definitions": {
    "core": "首轮配方候选；仍需完成版本、质量、去污和许可签署，不等于已批准商用",
    "optional": "按目标和消融结果加入的补集",
    "research_only": "非商用许可或仅适合研究的小数据／特定假设数据",
    "eval_only": "独立评测；train_prohibited=true，严禁训练",
    "local_required": "必须由业务方建设，公共数据不能替代"},
"provenance": {"previous_report": "llm-post-training-datasets-zh.md", "previous_asset_ids": PREVIOUS,
               "previous_assets_retained": 42, "text_assets_retained": TEXT_ASSET_COUNT,
               "multimodal_extension": "datasets-multimodal.yaml", "multimodal_assets_added": len(MM_ASSETS)},
"datasets": D,
"coverage_requirements": {k: {"required": True, "training_candidates": v[0], "eval_ids": v[1]} for k, v in COVERAGE.items()},
"excluded_or_deferred_candidates": [
    {"name": "PRISM Alignment", "status": "deferred", "reason": "本次官方数据卡访问返回 401，未核验当前字段、许可和规模，不写成已核验推荐项"},
    {"name": "Skywork-SynPref-40M", "status": "deferred", "reason": "论文可核实 40M 池与 26M 精选子集，但当前官方 HF API/README 返回 401，固定数据包与许可未核验"},
    {"name": "Qwen AutoIF", "status": "deferred", "reason": "官方数据卡本次返回 401；已有 Tulu Persona IF、IFEval-like filtered 与 VerInstruct，不凭二手清单晋升"},
    {"name": "WebDancer / WebSailor", "status": "deferred", "reason": "当前未形成可核验的固定训练数据卡与许可；WebLINX 仅补非商用静态轨迹，动态环境仍须专项建设"},
    {"name": "Mind2Web train", "status": "deferred", "reason": "官方声明研究用途且测试包单独分发；本版只将 1,341 测试任务列 eval_only，训练侧先用 WebLINX 研究轨迹"},
    {"name": "SWE-bench-extra", "status": "deferred", "reason": "本次原始数据卡访问返回 401；已有 SWE-Gym/SWE-smith/R2E-Gym，不为凑数纳入未核验项"},
    {"name": "LongAttn / LongABC", "status": "out_of_scope", "reason": "官方项目为长上下文继续预训练数据，不属于本 post-training 清单；不得当作长输出 SFT"},
    {"name": "τ-bench legacy", "status": "superseded", "reason": "旧任务已过时；本版使用 sierra-research/tau2-bench 的 τ-bench 2.0.0 text-v1，且不与 1.x 分数直接比较"}
] + MM_DEFERRED,
"global_preflight": ["固定 repo revision、文件哈希和实际 split", "按精确/近重复/语义/母题/仓库/网站/媒体内容谱系去重去污",
                    "许可、上游媒体、肖像／声音同意、教师服务条款和访问条件分别签署", "按有效 token、独立提示、媒体时长、任务和轨迹分别配比",
                    "数学/代码/工具/坐标/时空/音频验证器实际重跑", "固定图像尺寸、视频抽帧、音频采样率、codec 和 processor",
                    "eval_only 和私有时间外评测绝不进入训练"],
}

with (ROOT / "datasets-list.yaml").open("w", encoding="utf-8") as f:
    yaml.safe_dump(DOC, f, allow_unicode=True, sort_keys=False, width=120)

# 人类可读报告由同一 YAML 数据生成，避免计数漂移。
counts = Counter(x["usage_tier"] for x in D)
commercial = Counter(x["license"]["commercial_status"] for x in D if x["usage_tier"] not in {"eval_only", "local_required"})
bycat = defaultdict(list)
for x in D:
    bycat[x["category"]].append(x)

def cite(url):
    if url.startswith("internal://"):
        return "内部登记项"
    return f"[官方来源]({url})"

def scale(x):
    s = x["scale"]
    return f'{s["value"]:,} {s["unit"]}；{s["note"]}' if s["value"] is not None else f'{s["unit"]}；{s["note"]}'

lines = [
"# Base 与多模态模型后训练 datasets-list",
"",
"> 范围：文本、图像、视频、音频 Base 模型的 instruction/SFT、偏好、RLVR、PRM、Agent 与独立评测数据物料。这里的“完整”是能力与治理覆盖完整，不是穷尽公开数据集，也不代表所有条目已获商用批准。",
"",
"## 1. 验收结论",
"",
f"- 共 **{len(D)} 项资产**：文本 **{TEXT_ASSET_COUNT}** 项，多模态扩展 **{len(MM_ASSETS)}** 项；最初 **{len(PREVIOUS)}/{len(PREVIOUS)}** 保留。",
"- " + "；".join(f"**{k} {v}**" for k, v in sorted(counts.items())) + "。",
f"- **{len(COVERAGE)} 项必需能力均有训练候选和独立评测引用**，结构覆盖已闭合；实际训练仍受版本、许可、质量、去污和验证器签署约束。",
"- **现有商用默认／研究隔离配方仍是 ERNIE 文本专用**：多模态资产不会自动进入；多模态 Base、processor 与硬件未指定前不伪造启动配方。",
"- 公开数据无法替代八类本地物料：真实业务中文、无需工具负例、正常请求防过拒、领域安全、私有／时间外评测、真实业务多模态、多模态偏好／音频 RL、本地 GUI 动作安全。",
"- **eval_only 资产严禁训练**；同 repo 的训练与测试切分、静态 GUI 轨迹与在线环境均分开管理。",
"",
"## 2. 推荐配方骨架（不是全量混用清单）",
"",
"| 阶段 | 首轮候选 | 使用原则 |",
"|---|---|---|",
"| 通用 SFT | Dolci-Instruct-SFT 或 Tulu 3 SFT Mixture；人工小集可补 Dolly | 主集先二选一；按有效 token 和子集消融，避免大合集直接相加 |",
"| 中文与多语言 | 本地真实业务中文 + COIG-PC-Lite + Aya Dataset；研究侧补 M2Lingual | COIG 与中文 R1 蒸馏先复核上游；Aya 与 Aya Collection 按来源去重 |",
"| 精确指令 | Tulu 3 Persona IF + IFEval-like filtered；需要 RL 时再加 VerInstruct | 硬约束用程序验证，IFEval 只做评测；IFEval-like 必须另行去污 |",
"| 长文、长输出与引用 | LongCite-45k + LongForm；长输入不足时加 LongAlign | 长输入、长输出和引用分别验收；LongForm test 独立 |",
"| 数学 SFT/RLVR | OpenMathInstruct-2 降采样或 OpenMathReasoning；DAPO-Math-17k/DeepScaleR | 母题去污、答案等价验证，MATH-500/GSM8K/Omni-MATH/MGSM 隔离 |",
"| 代码 SFT/RLVR | OpenCodeInstruct 或 OpenCodeReasoning；TACO/CodeContests/AceCode | 蒸馏与可执行题分开，沙箱重跑并保留隐藏测试 |",
"| 工具与浏览 | xLAM + ToolACE + ToolMind + 本地不调用负例；研究侧补 WebLINX | 固定 Schema、实际执行和来源去重；静态网页轨迹不等于动态环境 |",
"| 偏好/奖励模型 | HelpSteer3 或 HelpSteer2；按许可补 Arena/Skywork v0.2 | 保留同提示切分；RewardBench/RewardBench 2 仅评测 |",
"| 安全与 Agent 安全 | Aegis 2.0 分类 + 本地政策/防过拒/工具注入数据；研究侧补 FalseReject | 危险原文不直接当普通聊天 SFT；同时测拒答、过拒、攻击成功率与任务效用 |",
"| PRM/Agent | PRM800K；Search-R1/SWE-Gym/Nemotron RL 等按环境能力选择 | 严格切分；环境、任务、轨迹、训练子集和 RL／蒸馏配置分别计数 |",
"| 视觉指令与文档 | PixMo-Ask-Model-Anything／PixMo-Docs＋本地中文多模态；大合集按 config 消融 | 图像 SHA、隐私、上游权利和 OCR／定位格式分别验收；558K 对齐预训练不纳入 |",
"| 多图与视频 | Mantis＋LLaVA-Video／VideoChat-Flash；Molmo2-VideoPoint 补时空指向 | 视频数、问答数、帧数、时长和媒体 token 分开配比；固定字幕与抽帧协议 |",
"| 多模态偏好／RLVR | 人类偏好、AI 反馈、构造负例分 profile；R1-Onevision／Visual-RFT 按任务选 | 不混标偏好来源；数学、坐标、检测和格式奖励分别重跑 |",
"| 音频与 GUI | VoiceAssistant＋本地音频偏好；OS-Atlas action＋GUIOdyssey＋本地动作安全 | 固定 SNAC／采样率；GUI 区分 episode、action step、grounding 和在线任务成功率 |",
"| 多模态安全 | VLGuard＋本地政策；SPA-VL／SafeVid 研究隔离 | chosen 也需安全审核；同时测 ASR、正常请求效用、幻觉和过拒 |",
"",
"## 3. 能力覆盖矩阵",
"",
"| 能力 | 训练候选 | 独立评测 |",
"|---|---|---|",
]
for cap, (tr, evs) in COVERAGE.items():
    lines.append(f"| `{cap}` | {', '.join('`'+x+'`' for x in tr)} | {', '.join('`'+x+'`' for x in evs)} |")
lines += ["", "## 4. 分层数量与许可状态", "", "### 使用层级", "", "| usage_tier | 数量 |", "|---|---:|"]
for k, v in sorted(counts.items()):
    lines.append(f"| {k} | {v} |")
lines += ["", "### 公共训练／研究资产的 commercial_status", "", "| 状态 | 数量 | 含义 |", "|---|---:|---|"]
meanings = {"allowed_with_obligations": "许可字段较明确，但仍须署名、上游和教师条款审查", "noncommercial": "非商用研究隔离", "review_required": "许可、访问条件、上游或教师条款待复核"}
for k, v in sorted(commercial.items()):
    lines.append(f"| {k} | {v} | {meanings.get(k, '')} |")
lines += ["", "## 5. 全量资产目录", ""]
for cat in sorted(bycat):
    lines += [f"### {cat}", "", "| 数据集／ID | 模态 | 阶段／层级 | 规模与版本口径 | 许可／商用状态 | 建议与主要风险 | 来源 |", "|---|---|---|---|---|---|---|"]
    for x in bycat[cat]:
        lines.append(f'| {x["name"]}<br>`{x["id"]}` | {", ".join(x["modalities"])} | {", ".join(x["stages"])}／{x["usage_tier"]} | {scale(x)} | {x["license"]["id"]}／{x["license"]["commercial_status"]} | {x["recommendation"][0]}；风险：{"；".join(x["risks"])} | {cite(x["source"]["url"])} |')
    lines.append("")
lines += [
"## 6. 关键去重与隔离关系", "",
"- Aya Collection 内含 `dataset_name=Aya-Dataset` 记录，**Aya Dataset + Aya Collection 不得直接相加**；M2Lingual 也由 Aya 种子演化，需跨集谱系去重。",
"- Infinity-Instruct 含 OpenHermes、FLAN、BELLE、COIG-CQIA、WildChat 等上游，必须做来源级去重和继承许可审查。",
"- OpenMathInstruct-2 基于 GSM8K/MATH 母题增广；OpenCodeInstruct/OpenCodeReasoning/TACO/CodeContests/APPS 等按母题谱系去重，不能只按文本哈希。",
"- ToolMind 与 xLAM、Glaive、ToolACE、When2Call、APIGen-MT、τ-bench 等有来源级重叠；τ-bench 2.0 的公开评测任务绝不能因轨迹增广进入训练。",
"- PRM800K 与 PathFinder-PRM 继承 MATH 切分风险；MATH-500、Omni-MATH、ProcessBench、PRMBench、RewardBench、LiveCodeBench、BFCL、SWE-bench Verified 全部严禁训练。",
"- LongForm、FalseReject、Enigmata、WebLINX、Mind2Web 的训练与测试必须按版本和切分隔离；同一 HF repo 不代表可以混用。",
"- Arena、Tulu Preference、RewardBench 2 同时含用户提示与不同供应商模型输出；合集或提示的许可不自动覆盖模型输出。",
"",
"## 7. 尚未闭合的真实缺口", "",
"1. **中文精确指令与多语言人类偏好仍偏弱**：IFEval-like、M2Lingual 和中文 R1 蒸馏以合成数据为主，不能替代中文人工约束数据和多语言人工偏好。",
"2. **长输出已有结构补集，但全局一致性未闭合**：LongForm 可训练长回答，仍需事实一致性、跨章节依赖、多文档冲突和真实业务长文私有评测。",
"3. **开放式通用推理缺少可靠自动奖励**：Enigmata 闭合的是规则谜题 RLVR，不代表开放问答、科学推理和通用写作都可验证。",
"4. **浏览 Agent 只有非商用静态研究轨迹**：WebLINX＋Mind2Web 补上了结构空缺，但可商用训练物料、动态网站环境、账号安全和在线回放仍未闭合。",
"5. **Agent 安全与业务边界必须由自有数据闭合**：AgentHarm/AgentDojo 只做评测；真实工具返回注入、数据外泄、危险动作、中文正常请求防过拒和私有时间外评测仍需本地建设。",
"6. **本清单未下载全量数据、未固定所有 revision、未执行样本级验证**；这些是训练前必做步骤，不在静态调研中冒充完成。",
"",
"## 8. 训练前门禁", "",
]
for x in DOC["global_preflight"]:
    lines.append(f"- [ ] {x}")
lines += ["", "机器校验：`python validate_datasets_list.py datasets-list.yaml`。", ""]
from dataset_markdown_links import link_dataset_table_entries
report = link_dataset_table_entries("\n".join(lines), {item["id"]: item for item in D})
(ROOT / "datasets-list.md").write_text(report, encoding="utf-8")
print(f"Wrote {len(D)} assets, {len(COVERAGE)} required capabilities")
print("usage_tier:", dict(sorted(counts.items())))
print("commercial_status:", dict(sorted(commercial.items())))
