# 事件驱动投资分析专家 (Event-Driven Investment Analysis Expert)

> 一个可被任何 AI Agent 调用的金融分析 Skill，将宏观事件转化为结构化的跨市场投资分析报告。

## 概述

当科技突破、产品发布、政策变化或地缘政治事件发生时，市场往往在数周甚至数月后才充分定价。本技能提供一套完整的七阶段分析框架，从事件解构到供应链图谱构建，再到估值推演和目标价测算，帮助快速识别被低估的跨市场投资机会。

## 方法论框架

```
事件输入 → 事件解构与市场定位 → 供应链/价值链图谱 → 标的筛选与分层
       → 数据获取（financial-data-query API）→ 估值框架选择
       → 目标价测算（6期+详细逻辑）→ 报告生成（JSON+HTML）
```

## 核心能力

| 阶段 | 能力 |
|------|------|
| **一** | 事件分类、影响力评估、市场映射、历史对标 |
| **二** | Tier 1/2/3 供应链分级、关联度/预期差/弹性评分 |
| **三** | 首选/次选筛选、微型股限制、港股通加成、亏损标的移除规则 |
| **四** | 多市场实时价格获取（美股/港股/A股），统一符号规范 |
| **五** | PE驱动 / EPS驱动 / 远期盈利折现 / PS估值 四框架决策树 |
| **六** | 6期目标价 + 完整计算逻辑 + 业务增量 vs PE修复双路径 |
| **七** | JSON数据层 + HTML报告 + 入选以来表现追踪 |

## 估值哲学

**新易盛范式（10倍股公式）**：

```
回报 = EPS增长倍数 × PE变化倍数

✅ 正确：10x = EPS×10 × PE×1.0（PE不变，回报全部来自EPS）
❌ 错误：10x = EPS×2 × PE×5（PE膨胀不可持续）
```

**PEG≈1 纪律**：PE必须匹配增速。EPS 3年CAGR=30% → 合理PE 25-35x。

## 实战验证

| 案例 | 事件 | 覆盖范围 | 关键成果 |
|------|------|----------|----------|
| DeepSeek R1/V4 | LLM模型发布 | 港股科技板块 | 四维预测权重模型、数据校准流水线 |
| OpenAI Phone | AI硬件产品 | 33只标的（美股5+港股11+A股17） | PE→EPS驱动演进、10x候选筛选、入选以来+6.1%回报 |

## 文件结构

```
event-driven-investment-analysis/
├── SKILL.md                    # 核心技能定义（七阶段框架 + 校验清单）
├── reference-methodology.md    # 估值方法论详解
├── examples.md                 # 两个实战案例完整数据
└── scripts/
    ├── template_build.py       # 数据构建脚本模板（可复用）
    └── template_html.py        # HTML报告生成模板（可复用）
```

## 使用方式

**作为 Qoder/Claude Code Skill**：

将本仓库克隆到 `.qoder/skills/event-driven-investment-analysis/`，AI Agent 会自动加载并在用户提及金融事件分析时触发。

**独立使用**：

1. 阅读 [SKILL.md](SKILL.md) 了解完整方法论
2. 参考 [examples.md](examples.md) 中的实战案例
3. 复制 `scripts/template_build.py` 和 `scripts/template_html.py` 作为起点
4. 使用 `financial-data-query` skill 获取实时价格数据

## 工具依赖

- **financial-data-query**：实时/历史金融数据查询（三步流程：工具召回→实体识别→正式查询）
- **search_web**：事件背景研究和基本面数据获取
- **Python 3**：数据组装和报告生成

## License

MIT
