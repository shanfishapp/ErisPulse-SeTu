[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

# ErisPulse-SeTu

<p>
  <a href="https://pypi.org/project/ErisPulse-SeTu/"><img src="https://img.shields.io/pypi/v/ErisPulse-SeTu" alt="PyPI"></a>
  <a href="https://pypi.org/project/ErisPulse-SeTu/"><img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python"></a>
</p>

ErisPulse 的色圖隨機取得與互動式搜尋模組，內建三個圖源 API。

## 功能

- `/色图` 隨機取得一張圖片
- `/搜索色图` 依標籤、PID 或作者進行互動式搜尋
- `/切换api` 切換目前圖源
- `/色图状态面板` 檢視模組狀態，同一資料經 `get_status` 服務對外提供
- 回覆依適配器能力在 Html、Markdown、Image、文字連結之間逐級回落

## 安裝

```bash
epsdk install SeTu
```

需要 ErisPulse 2.10.0 或更高版本。

## 指令

| 指令 | 別名 | 說明 |
|------|------|------|
| `/色图` | `/随机色图`、裸文字 `色图` / `随机色图` | 隨機取得一張圖片 |
| `/搜索色图` | 裸文字 `搜索色图` | 進入互動式搜尋 |
| `/切换api` | 裸文字 `切换api` | 切換圖源 |
| `/色图状态面板` | 裸文字 `色图状态面板` | 檢視模組狀態 |

指令名為中文字面量；指令前綴可在框架指令設定中修改。

## 圖源

| 圖源 | 標籤搜尋 | PID 搜尋 | 作者搜尋 | 備註 |
|------|----------|----------|----------|------|
| lolicon | 支援 | 支援 | 支援 | 預設 |
| mossia | 不支援 | 支援 | 支援 | |
| anosu | 支援 | 不支援 | 不支援 | |

## 設定

設定沿用 1.2.x 的 `SeTu` 節與鍵名，既有設定檔無需改動即可載入。

| 鍵 | 預設值 | 說明 |
|----|--------|------|
| `current_api` | `lolicon` | 目前圖源 |
| `max_retries` | `10` | 隨機圖片取得的最大重試次數 |
| `r18_pass` | `false` | 是否允許搜尋 R18 內容 |

請求逾時、互動逾時與回傳數量範圍均為模組類別常數。

## 互動式搜尋

1. 傳送 `/搜索色图`。
2. 選擇標籤、PID 或作者搜尋。
3. 輸入搜尋條件（標籤最多 3 個）。
4. 選擇是否包含 R18 內容（PID 搜尋跳過此步驟）；需要先開啟 `r18_pass`。
5. 輸入回傳數量（1-20）。
6. 以空格分隔選擇要檢視的圖片序號。

## 開發

```bash
pytest tests
ruff check .
```

測試離線執行：不發起真實網路請求，不讀取使用者設定。

## 授權條款

MIT
