# ErisPulse-SeTu 开发事项

你必须遵守以下规则：

## 协议与兼容
- 1. 模块经入口点组 `erispulse.module` 注册：`SeTu = SeTu:Main`（`BaseModule` 子类）；注册名 `SeTu` 即配置节与 `sdk.module.get()` 参数
- 2. 命令名、别名与裸文本触发方式沿用 1.2.x：`色图`（别名 `随机色图`）、`搜索色图`、`切换api`（别名 `切换API`）、`色图状态面板`；对外服务在 `get_meta().services` 声明白名单（当前 `get_status`）
- 3. 配置键 `current_api` / `max_retries` / `r18_pass` 与配置节 `SeTu` 不得改名或改语义；旧配置文件必须原样可读，新增键只做带默认值的增量
- 4. 图源能力表 `API_SOURCES`（lolicon / mossia / anosu）为模块内置契约：`supports_tags` / `supports_pid` / `supports_author` 与实际请求分支同步修改
- 5. 框架为软依赖：`dependencies` 为空，不声明 ErisPulse 硬依赖；最低版本在 `[tool.erispulse].min_sdk` 与 `get_meta().min_sdk_version` 两处一致声明（当前 2.10.0），用到更新 API 时同步抬版

## 代码与测试
- 6. 公共方法完整 docstring（:param/:return/:raises）与类型标注；注释只写客观事实，不写设计缘由与历史叙事
- 7. 修 bug 先有红测试；测试离线运行，禁止真实网络请求与读取用户 config；异常路径与正常路径同等对待
- 8. 行为参数（请求超时、交互超时、返回数量范围、标签上限、发送间隔）集中为 `Main` 类常量，不散落硬编码
- 9. 用户可见文案一律走 `I18nClass` 五语键（zh-CN / zh-TW / en / ja / ru），新增键同步全部语言；配置字段 `description` 使用 i18n 字典
- 10. 发送统一走 Send DSL（`event.reply`），按 Html → Markdown → Image → 文本链接逐级回落，不直接调用适配器私有方法

## 文档与发布
- 11. README 分语言（英 README.md + 中 README.zh-CN.md + 繁中/日/俄），简洁事实式；用户可感知变更更新 CHANGELOG（净差异，不记过程）
- 12. 版本号三处一致：pyproject.toml、包内 `__version__`、CHANGELOG

## 提交信息
- 13. 一行主题：Conventional Commits 类型前缀 + 中文概述；禁括号副标题、禁过程状态注记；细节归 CHANGELOG
