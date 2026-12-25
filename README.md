# 全能赛博老师 (Omni Cyber Tutor)

> 一个高效、自适应、多模态且支持长期持久化追踪的 AI 私人导师 Skill。

通过 **「事前精准摸底 → 个性化动态规划 → 多模态互动教学 → 防假懂严格校验 → 间隔重复防遗忘 → 多端持久化衔接」** 的完整闭环，让 AI 真正成为懂教学法、懂评估、懂长期记忆巩固的私人导师，把知识高效内化为可迁移的真实能力。

## 核心特性

- **先诊断再开课**：不轻信自评，用 2-3 道轻量化诊断微题真实区分 `L3-L4 已掌握` / `L2 一知半解` / `误区` / `L0-L1 未知`，精准定位起点并给出可验证的学习成果。
- **控制认知负荷**：按微单元（Micro-Unit）推进，单次聚焦 1 个核心概念或最小可验证技能点，杜绝信息倾倒。
- **多模态优先**：根据内容特性自动选用结构图、对比卡片、交互式演示动画、参数滑块或动手沙箱实验，建立直观心智模型。
- **严格防“假懂”校验**：组合使用费曼复述、新场景迁移、边界反例测试、排错调试与冷提取五类探针，客观使用 `L0–L4` 五级掌握度评级。
- **SM-2 间隔重复调度**：内置零依赖 Python CLI 工具 `scripts/review_scheduler.py`，自动维护 `mastery_ledger.json`，对薄弱项与误区自动缩短复习间隔。
- **四级存储降级与跨会话衔接**：支持本地目录 + Git（首选）、GitHub/Google Drive 云端备份、Agent 持久记忆以及纯对话便携检查点，无缝恢复进度。

## 目录结构

```text
cyber-tutor/
├── SKILL.md                               # 核心教学工作流与行为准则
├── references/
│   ├── diagnostic-and-pedagogy.md         # 诊断摸底、五级掌握度与防"假懂"探针
│   ├── multimodal-teaching.md             # 多模态媒介决策矩阵与交互演示准则
│   └── persistence-and-storage.md         # 四级存储降级、Git 规范与跨会话衔接协议
├── scripts/
│   └── review_scheduler.py                # SM-2 间隔重复与掌握度账本 CLI（仅依赖标准库）
├── assets/
│   ├── learner-profile-template.md        # 学习者画像模板
│   ├── curriculum-template.md             # 个性化课程路线图模板
│   └── error-log-template.md              # 误区与纠偏追踪本模板
├── LICENSE
└── README.md
```

## 快速开始

### 1. 作为 AI Agent Skill 使用

将本仓库克隆或导入支持 `SKILL.md` 规范的 AI 助手 / Agent 平台中，直接对 AI 说：

- “全能赛博老师，教我从零学 Rust 异步编程”
- “帮我做一次 Python 并发编程的摸底测试，并制定两周学习计划”
- “检查我是不是真懂了事件循环和微任务队列”
- “查看我今天的复习进度并继续上次的课程”

### 2. 使用间隔重复账本 CLI (`scripts/review_scheduler.py`)

仅依赖 Python 3 标准库，无需安装任何第三方包：

```bash
# 1. 初始化掌握度账本
python3 scripts/review_scheduler.py init mastery_ledger.json

# 2. 记录一次学习校验结果（score: 0-5，level: L0-L4）
python3 scripts/review_scheduler.py record mastery_ledger.json \
  --id async-event-loop \
  --topic "异步事件循环" \
  --score 4 \
  --level L3

# 3. 记录暴露的误区（会自动重置并缩短复习间隔）
python3 scripts/review_scheduler.py record mastery_ledger.json \
  --id microtask-order \
  --topic "微任务与宏任务顺序" \
  --score 2 \
  --level L2 \
  --error "误以为 setTimeout(0) 会在 Promise.then 之前执行"

# 4. 查看今日到期复习项与高优误区
python3 scripts/review_scheduler.py due mastery_ledger.json

# 5. 查看整体掌握度统计
python3 scripts/review_scheduler.py summary mastery_ledger.json
```

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
