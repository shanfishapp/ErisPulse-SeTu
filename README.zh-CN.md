[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

# ErisPulse-SeTu

<p>
  <a href="https://pypi.org/project/ErisPulse-SeTu/"><img src="https://img.shields.io/pypi/v/ErisPulse-SeTu" alt="PyPI"></a>
  <a href="https://pypi.org/project/ErisPulse-SeTu/"><img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python"></a>
</p>

ErisPulse 的色图随机获取与交互式搜索模块，内置三个图源 API。

## 功能

- `/色图` 随机获取一张图片
- `/搜索色图` 按标签、PID 或作者进行交互式搜索
- `/切换api` 切换当前图源
- `/色图状态面板` 查看模块状态，同一数据经 `get_status` 服务对外提供
- 回复按适配器能力在 Html、Markdown、Image、文本链接之间逐级回落

## 安装

```bash
epsdk install SeTu
```

需要 ErisPulse 2.10.0 或更高版本。

## 命令

| 命令 | 别名 | 说明 |
|------|------|------|
| `/色图` | `/随机色图`、裸文本 `色图` / `随机色图` | 随机获取一张图片 |
| `/搜索色图` | 裸文本 `搜索色图` | 进入交互式搜索 |
| `/切换api` | 裸文本 `切换api` | 切换图源 |
| `/色图状态面板` | 裸文本 `色图状态面板` | 查看模块状态 |

命令名为中文字面量；命令前缀可在框架命令配置中修改。

## 图源

| 图源 | 标签搜索 | PID 搜索 | 作者搜索 | 备注 |
|------|----------|----------|----------|------|
| lolicon | 支持 | 支持 | 支持 | 默认 |
| mossia | 不支持 | 支持 | 支持 | |
| anosu | 支持 | 不支持 | 不支持 | |

## 配置

配置沿用 1.2.x 的 `SeTu` 节与键名，既有配置文件无需改动即可加载。

| 键 | 默认值 | 说明 |
|----|--------|------|
| `current_api` | `lolicon` | 当前图源 |
| `max_retries` | `10` | 随机图片获取的最大重试次数 |
| `r18_pass` | `false` | 是否允许搜索 R18 内容 |

请求超时、交互超时与返回数量范围均为模块类常量。

## 交互式搜索

1. 发送 `/搜索色图`。
2. 选择标签、PID 或作者搜索。
3. 输入搜索条件（标签最多 3 个）。
4. 选择是否包含 R18 内容（PID 搜索跳过该步骤）；需要先开启 `r18_pass`。
5. 输入返回数量（1-20）。
6. 空格分隔选择要查看的图片序号。

## 开发

```bash
pytest tests
ruff check .
```

测试离线运行：不发起真实网络请求，不读取用户配置。

## 许可证

MIT
