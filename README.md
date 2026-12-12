[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

# ErisPulse-SeTu

<p>
  <a href="https://pypi.org/project/ErisPulse-SeTu/"><img src="https://img.shields.io/pypi/v/ErisPulse-SeTu" alt="PyPI"></a>
  <a href="https://pypi.org/project/ErisPulse-SeTu/"><img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python"></a>
</p>

Image random fetch and interactive search module for ErisPulse, with three built-in image source APIs.

## Features

- Fetch a random image with `/色图`
- Interactive search by tag, PID or author with `/搜索色图`
- Switch the active image source with `/切换api`
- Show the status panel with `/色图状态面板`; the same data is exposed as the `get_status` service
- Reply strategy picks Html, Markdown, Image or a plain text link based on adapter capability

## Install

```bash
epsdk install SeTu
```

Requires ErisPulse 2.10.0 or newer.

## Commands

| Command | Aliases | Description |
|---------|---------|-------------|
| `/色图` | `/随机色图`, bare `色图` / `随机色图` | Fetch a random image |
| `/搜索色图` | bare `搜索色图` | Start an interactive search |
| `/切换api` | bare `切换api` | Switch the image source |
| `/色图状态面板` | bare `色图状态面板` | Show module status |

Command names are literal Chinese strings; the command prefix is configurable through the framework command settings.

## Image sources

| Source | Tag search | PID search | Author search | Notes |
|--------|------------|------------|---------------|-------|
| lolicon | yes | yes | yes | default |
| mossia | no | yes | yes | |
| anosu | yes | no | no | |

## Configuration

Configuration keeps the 1.2.x keys under the `SeTu` section; existing configuration files load without changes.

| Key | Default | Description |
|-----|---------|-------------|
| `current_api` | `lolicon` | Active image source |
| `max_retries` | `10` | Maximum retries for random image fetching |
| `r18_pass` | `false` | Allow R18 content in search |

Request timeout, interaction timeout and the result count range are module class constants.

## Interactive search

1. Send `/搜索色图`.
2. Choose tag, PID or author search.
3. Enter the search conditions (at most 3 tags).
4. Choose whether R18 content is included (PID search skips this step); `r18_pass` must be enabled for R18 content.
5. Enter the number of results (1-20).
6. Select the images to view, separated by spaces.

## Development

```bash
pytest tests
ruff check .
```

Tests run offline: no real network requests and no user configuration are read.

## License

MIT
