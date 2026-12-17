# 场景调试器

目标：不必从草稿逐级审批，即可稳定复现任意前端可达场景。先检查已有 Storybook、MSW、mock server、测试路由、fixture builder；优先复用，缺失才新增。小项目可仅用测试 fixture + 参数化页面测试，无需独立 UI。

建议能力：节点/业务状态/任务状态、actor 和任务归属、业务类型及阈值、表单数据、请求成功/失败/延迟、权限解释、当前可用操作。用稳定 scenario ID 进入，如 `/__dev__/workflow?scenario=S-FINANCE-OWNER-HIGH`（示例路径）。输入只用于 fixture 选择，不得影响生产权限。

用 fixtures 构造合法最小数据；非法组合明确标记为负向测试。为条件边界创建独立场景。支持 reset，保证测试间隔离。将 fixture 和 spec scenario ID 关联；提供稳定 locator（优先 accessible role/label，必要时 test ID）。

使用编译期 dev/test guard、独立测试入口或构建排除；生产不可访问模拟角色接口、mock 路由、调试面板。禁止连接真实生产写接口。验证生产构建不暴露调试入口。mock 只证明前端行为，真实多角色集成仍需授权测试环境、独立账号、可重置数据。
