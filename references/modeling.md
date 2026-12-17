# 业务建模与审核指南

## 来源和状态
区分原始事实、推断、现状与决策。source 字段使用可定位引用，例如 `PRD v2 §3.4`、`原型 12/财务审批/驳回弹窗`、`2026-xx-xx 用户确认`。无法读取的源标记不可访问。`specified` 不意味着已经通过 Gate A。规则若依赖未确认条件，应为 assumed/unknown；不进入批准切片。对互相冲突的明确来源记录冲突及业务所有者。禁止为了填表发明规则。

## 建模清单
- 角色不是权限本身：区分岗位、申请人关系、任务处理人、候选人、代理人、跨组织/数据权限、多角色冲突。
- 区分业务状态、流程节点、任务状态、页面模式；并行审批可同时存在多个活动任务，不能硬套单一枚举。
- 状态转换表：当前节点/状态、actor 条件、事件、guard、校验、目标状态、副作用、失败后状态、来源；考虑会签、加签、撤回、退回、转交、终止、重复与并发（仅适用业务）。
- 字段矩阵：字段稳定 key、表单/分组、场景、visible、editable、required、default、validation、联动、隐藏后保留/清除/提交策略。可见不等于允许后端返回敏感数据。区分展示只读、disabled、提交 payload。
- 操作矩阵：可见、可用、禁用原因、前置校验、确认弹窗、接口、payload、成功/失败、跳转、数据刷新、重复提交策略。
- 决策表：条件组合、优先级、互斥/覆盖、默认策略、阈值及等于边界。识别条件重叠/缺失。未知策略应标记而非擅自补全；权限未知默认不开放敏感操作，并报告。
- 可达性：从真实流程图和任务归属建立有效场景；补非法角色/节点组合用于负向测试；避免穷举无意义组合。

## 推荐人工审核文档 review.md
1. 范围/非范围/来源访问状态。
2. 流程图（Mermaid 或表格）和转换表，包含异常路径。
3. 角色与任务关系、字段矩阵、操作矩阵（默认列+差异优先，明确继承/覆盖）。
4. 条件决策表、接口契约及未确定的副作用。
5. 待确认项：ID、冲突/未知、影响、选项、建议、阻塞范围。
6. 验收映射和覆盖摘要（按场景、规则、异常类型）。
7. 人工批准记录：批准范围、来源、版本、日期，未批准项。

## spec.json 约定
version 为基线版本字符串；sources 含 id/location/status；rules 含 id/kind/title/status/sourceIds/statement；scenarios 含 id/title/context（包含必要节点/状态、actor、数据条件）；cases 含 id/title/ruleIds/scenarioId/level/input/expected；questions 含 id/title/status/blocking/ruleIds；approval 含 business/acceptance 两个对象，分别有 status/source/version/ruleIds/caseIds（business 的 caseIds 可空）。范围以 business.ruleIds 和 acceptance.caseIds 为准。excluded 或未知内容不假装已通过；报告明确未覆盖范围。input、expected 使用具体结构化值或可判定文字，不能仅写“符合需求”。
