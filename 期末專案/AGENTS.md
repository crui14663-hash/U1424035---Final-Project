# AGENTS.md — 健身與飲食分析系統（ATELIER FIT）開發與維護指南

本文件提供給協作開發者與 AI Coding Agents 快速了解本專案架構、模組分工、開發規範與驗證方式。

---

## 1. 專案定位與核心技術棧

- **專案名稱**：ATELIER FIT · 健身與飲食分析系統（Fitness & Diet Analysis System）
- **核心目標**：結合「多人帳號獨立空間」、「重量／有氧訓練量化追蹤」、「Gemini 多模態飲食營養辨識」與「7 天／30 天週期習慣綜合評估」。
- **技術棧**：
  - Python `3.12+`
  - 前端介面：`Gradio >= 5.0.0`（實測相容 `Gradio 6.34.0`）
  - AI 核心：`google-genai >= 1.0.0`（預設模型 `gemini-2.5-flash`）＋ `Pydantic >= 2.7.0`
  - 視覺化與數據：`Plotly >= 5.20.0`、`Pandas >= 2.2.0`、`Pillow >= 10.0.0`
  - 環境變數：`python-dotenv >= 1.0.0`

---

## 2. 檔案與模組結構

| 檔案 | 職責說明 |
| --- | --- |
| `app.py` | Gradio `gr.Blocks` 前端介面、質感風 `CUSTOM_CSS`、登入註冊閘門、`gr.State` 工作階段管理與所有 UI 事件綁定 |
| `storage.py` | PBKDF2-SHA256 密碼雜湊驗證（`data/users.json`），以及依帳號隔離的 `data/users/<username>/` JSON CRUD |
| `ai_service.py` | 封裝 `google-genai` SDK、Pydantic `DietAnalysisResult` 結構化輸出、多模態圖片／文字營養分析與週期 Markdown 報告生成 |
| `analytics.py` | 7 天／30 天統計摘要運算（`compute_period_summary`）與 Plotly 圖表生成（趨勢折線圖、部位長條圖、營養素環圈圖） |
| `demo_data.py` | 產生過去 14 天模擬訓練與台灣飲食資料，支援 CLI 執行與 UI 一鍵匯入 |
| `index.html` | 專案靜態展示首頁（質感風功能導覽與互動分頁預覽，適用於 GitHub Pages） |
| `.env.example` | 環境變數範本（`GEMINI_API_KEY`、`GEMINI_MODEL`、`GRADIO_SHARE`） |
| `requirements.txt` | Python 相依套件清單 |

---

## 3. 關鍵開發規範與慣例（修改程式前必讀）

1. **多使用者資料隔離原則**：
   - 所有 `storage.py` 與 `analytics.py` 的讀寫函式皆需傳入 `username` 參數（不可共用全域單一檔案路徑）。
   - 前端必須透過 Gradio `gr.State`（`user_state`、`api_key_state`）維持個別瀏覽工作階段隔離。
2. **Gradio 5 / 6 相容性**：
   - Gradio 6 將 `theme` 與 `css` 參數從 `gr.Blocks()` 移至 `demo.launch()`。修改 `app.py` 時請保留 `inspect.signature` 檢查，勿寫死單一版本參數位置。
3. **高對比質感風配色（避免深色模式文字消失）**：
   - 介面採用暖象牙白（`#F7F5F0` / `#FFFFFF`）、深森林綠（`#2F5D50`）、香檳金（`#C48B5C`）與深炭黑文字（`#1C1B18`）。
   - `gr.themes.Soft().set(...)` 必須同時設定一般與 `*_dark` 色彩變數，確保使用者瀏覽器開啟 Dark Mode 時文字依然清晰可讀。
4. **全繁體中文介面與友善防呆**：
   - 所有 UI 標籤、按鈕、空狀態圖表與錯誤提示（缺少 API Key、401/403、429、網路異常、JSON 解析失敗）皆須以繁體中文明確呈現，嚴禁讓未捕獲異常導致應用程式崩潰。
5. **安全性與 Git 版控**：
   - 嚴禁將 `.env`（真實 API 金鑰）、`.venv/`、`data/`（使用者密碼雜湊與個人資料）與 `.gradio/` 提交至版控。

---

## 4. 常用執行與驗證指令（Windows PowerShell）

```powershell
# 啟動應用程式（預設嘗試建立 gradio.live 公開連結）
.\.venv\Scripts\python.exe app.py

# 產生 14 天預設測試假資料
.\.venv\Scripts\python.exe demo_data.py

# 快速驗證介面建構無語法或 Theme 錯誤
.\.venv\Scripts\python.exe -c "import app; app.build_app(); print('BUILD_OK')"
```
