# ATELIER FIT · 健身與飲食分析系統（多人帳號質感版）

結合「個人帳號獨立空間」、「重量／有氧訓練紀錄」、「AI 多模態飲食營養辨識」與「週期性習慣綜合評估」的智慧健身助手，使用 **Python + Gradio + Google Gemini API (`google-genai`) + Plotly** 打造，介面採用溫潤質感風（象牙白、森林鼠尾草綠與香檳金點綴）。

---

## 一、 專案目錄結構

```text
期末專案/
├── app.py              # Gradio 主應用程式（登入註冊閘門、質感風介面與事件綁定）
├── storage.py          # 多使用者帳號驗證（PBKDF2-SHA256）與獨立 JSON 資料存取
├── ai_service.py       # Google Gemini API 多模態飲食分析與週期綜合評估（Structured Output）
├── analytics.py        # 7 天 / 30 天數據彙整統計與質感風 Plotly 視覺化圖表
├── demo_data.py        # 一鍵生成過去 14 天模擬訓練與飲食資料（依帳號隔離寫入）
├── index.html          # 專案靜態介紹首頁（可直接用於 GitHub Pages 展示）
├── AGENTS.md           # 專案架構與 AI 協作開發指南
├── requirements.txt    # 專案相依套件清單
├── .env.example        # 環境變數設定範本（GEMINI_API_KEY、GRADIO_SHARE）
├── README.md           # 專案說明與操作指南
└── data/               # 執行後自動建立的本地資料夾
    ├── users.json      # 使用者帳號與加鹽雜湊密碼
    └── users/<帳號>/   # 每位使用者的獨立資料夾（profile.json / workouts.json / diets.json）
```

---

## 二、 環境安裝與啟動步驟

### 1. 建立虛擬環境並安裝套件

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. 設定 Google Gemini API Key（選填）

複製 `.env.example` 為 `.env`，並填入您的 [Google AI Studio](https://aistudio.google.com/apikey) API 金鑰：

```powershell
Copy-Item .env.example .env
```

編輯 `.env`：

```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
GRADIO_SHARE=true
```

> 登入系統後，每位使用者也可於左側欄「輸入個人 Gemini API Key（選填）」貼上自己的金鑰（僅保留於該次瀏覽工作階段）。

### 3. 啟動應用程式（含公開分享網址）

```powershell
python app.py
```

啟動後終端機將顯示：
- **本機網址**：`http://127.0.0.1:7860`
- **公開分享網址**：`https://xxxxxxxx.gradio.live`（可直接傳給老師或同學開啟使用；若要關閉公開分享可於 `.env` 設 `GRADIO_SHARE=false`）

---

## 三、 多人帳號與快速展示功能

1. **獨立帳號空間**：支援自行註冊新帳號、登入與登出，不同裝置／瀏覽器同時連線時會透過 `gr.State` 與 `data/users/<帳號>/` 完整隔離資料。
2. **一鍵建立體驗帳號**：登入頁面提供 **「🚀 一鍵建立體驗帳號（自動載入 14 天模擬展示資料）」** 按鈕，點一下即可取得專屬測試帳號與完整圖表。
3. **個人目標設定**：設定「增肌（Bulking）」或「減脂（Cutting）」、體重、每日目標熱量與蛋白質。
4. **每日訓練紀錄（Tab 1）**：自動計算總訓練量（`重量 × 組數 × 次數`），支援依日期／部位篩選與點擊列刪除。
5. **每日飲食與 AI 營養分析（Tab 2）**：支援照片＋文字多模態辨識、數值微調儲存與當日營養累計卡。
6. **週期性習慣綜合評估（Tab 3）**：切換 7 天／30 天檢視數據卡、熱量趨勢圖、部位訓練分布圖、營養素佔比圖，並產出 AI 綜合建議報告。
