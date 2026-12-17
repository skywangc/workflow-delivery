# workflow-delivery

面向复杂前端工作流的 Agent Skill v0.1。适用于 Pi，也使用通用 Agent Skills 目录格式。不需要额外框架；结构校验脚本依赖 Python 3 标准库。

## 安装（Pi）
将整个 `workflow-delivery/` 文件夹放到项目 `.pi/skills/` 或全局 `~/.pi/agent/skills/`，也可使用 `.agents/skills/`。在 Pi 中使用 `/reload` 或重启会话，执行：

```
/skill:workflow-delivery analyze 根据 @PRD.md 和原型分析采购审批流程，先不要写业务代码。
/skill:workflow-delivery implement 按已批准 specs/purchase 的规范实现。
/skill:workflow-delivery verify 验证财务审批和退回重提场景。
/skill:workflow-delivery fix 财务审批人无法编辑预算科目，先复现并添加回归测试。
/skill:workflow-delivery playground 为采购流程搭建可复现的开发场景入口。
```

`full` 也可启动完整流程，但遇到未确认业务或验收基线会停止。模式为自然语言约定，不是独立 CLI 参数。

## 产物（项目内）
`specs/<feature>/spec.json`、`review.md`、`verification.json`、`verification.md`。具体测试、mock 与 UI 文件遵循项目目录。可从已有项目规则和测试增量接入，不必整体重构。

## 校验
```
python3 scripts/check_spec.py assets/spec.template.json --stage draft
```
在项目内将输入路径改为实际 spec，使用 `--stage baseline` 检查批准和覆盖映射，`--stage delivery --report <verification.json>` 检查报告完整性。脚本只检查结构，不证明批准真实性、规则语义、测试执行或安全性。Skill 本身是指令，并不提供浏览器或强制拦截文件写入；硬约束需 CI、权限控制或 Pi Extension。

参考： https://docs.pi.dev/latest/skills
