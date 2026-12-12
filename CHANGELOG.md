# 更新日志

所有版本更新遵循 [语义化版本控制](https://semver.org/lang/zh-CN/) 规范。同一版本内多次修改更新既有条目为最终形态，不追加过程记录。

## [1.3.0] - 2026-12-12

**版本摘要**

模块按 ErisPulse 2.x 规范完成现代化重构：继承 `BaseModule`，配置改为声明式 `ConfigClass`，翻译键覆盖五语，路由与发送统一走装饰器与 Send DSL。1.2.x 的命令、别名与配置键全部保持兼容。

**升级建议**

从 1.2.3 升级无需改动配置：`SeTu` 配置节与 `current_api` / `max_retries` / `r18_pass` 三个键名、语义均不变。

**注意事项**

- 最低 SDK 版本为 `2.10.0`（声明式 `ConfigClass`、`I18nClass`、`ModuleMeta` 与 `Event.supports` / `wait_reply` 均在该版本可用）。
- 模块不再依赖 `aiohttp`，HTTP 请求统一走框架 `sdk.client`，安装后无第三方运行时依赖。
- 搜索交互按会话隔离：同一会话同时只允许一个进行中的搜索，不同会话互不影响。

### 新增

- 对外服务 `get_status`（已在 `get_meta().services` 白名单声明）：返回当前图源、R18 开关、重试次数与各图源能力。
- 五语翻译键（zh-CN / zh-TW / en / ja / ru）：所有用户可见回复随框架语言切换。

### 变更

- 模块入口改为 `BaseModule` 子类，提供 `get_meta()` / `get_load_strategy()` / `on_load()` / `on_unload()`；命令与裸文本触发改为 `@command` / `@message.on_message` 装饰器注册，接入框架命令治理与帮助体系。
- 配置改为声明式 `ConfigClass`（含 i18n 描述与 UI 元数据），通过 `self.cfg` 实时读取；`/切换api` 改为单键持久化 `SeTu.current_api`。
- 配置的 `current_api` 为未知图源时回退 `lolicon` 并记录警告。
- 发送统一走 Send DSL（`event.reply`），按平台能力 Html → Markdown → Image → 文本链接逐级回落。

### 修复

- 搜索交互状态改为按会话（平台 + 会话 ID）隔离，修复同一用户在不同会话的搜索互相覆盖的问题；交互超时与清理由框架会话等待机制接管，不再遗留后台超时任务。

## [1.2.3] - 2026-12-12

- 声明类属性 `min_sdk_version = "2.10.0"`：ErisPulse 低于该版本时加载期报错并跳过本模块。
- 审计确认所用 SDK API（sdk.env 配置读写、adapter.on、list_sends hasattr 兜底、Send DSL）均为 2.10.0 基线能力，地板定稿 2.10.0。
