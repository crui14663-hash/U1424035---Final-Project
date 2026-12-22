"""Google Gemini API 多模態飲食辨識與週期性綜合評估模組。

預設從 .env 讀取 GEMINI_API_KEY，同時支援多使用者於單次工作階段自行輸入金鑰覆寫。
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from PIL import Image
from pydantic import BaseModel, Field, ValidationError

ENV_PATH = Path(__file__).resolve().parent / ".env"
DEFAULT_MODEL = "gemini-2.5-flash"


class DietAnalysisResult(BaseModel):
    """Gemini 結構化輸出格式：單餐食物與營養素估算。"""

    items: list[str] = Field(
        description="辨識出的餐點項目清單，例如 ['舒肥雞胸肉 200g', '地瓜 1 條']",
    )
    calories: float = Field(ge=0, description="預估總熱量 (kcal)")
    protein_g: float = Field(ge=0, description="預估蛋白質總量 (g)")
    carbs_g: float = Field(ge=0, description="預估碳水化合物總量 (g)")
    fat_g: float = Field(ge=0, description="預估脂肪總量 (g)")
    comment: str = Field(description="一句簡短且具建設性的繁體中文單餐營養點評")


def _load_env() -> None:
    if ENV_PATH.exists():
        load_dotenv(dotenv_path=ENV_PATH, override=True)
    else:
        load_dotenv(override=True)


def get_model_name() -> str:
    _load_env()
    model = (os.getenv("GEMINI_MODEL") or "").strip()
    return model or DEFAULT_MODEL


def _resolve_api_key(api_key_override: str | None = None) -> tuple[str, str]:
    """依序解析工作階段自訂金鑰或 .env 環境變數，回傳 (key, source)。"""
    custom = (api_key_override or "").strip()
    if custom and custom != "your_gemini_api_key_here":
        return custom, "個人工作階段金鑰"

    _load_env()
    env_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if env_key and env_key != "your_gemini_api_key_here":
        return env_key, "系統 .env 金鑰"
    return "", ""


def get_api_key_status(api_key_override: str | None = None) -> tuple[bool, str]:
    """檢查 Gemini API 金鑰狀態並回傳友善繁中提示。"""
    key, source = _resolve_api_key(api_key_override)
    if not key:
        return (
            False,
            "⚠️ 尚未偵測到有效的 `GEMINI_API_KEY`。系統管理員可於 `.env` 設定，或您可於下方輸入個人專屬金鑰（僅保留於本次瀏覽工作階段）。",
        )
    return True, f"✅ AI 服務已就緒（來源：{source}｜模型：`{get_model_name()}`）"


def _create_client(api_key_override: str | None = None) -> tuple[genai.Client | None, str]:
    ok, msg = get_api_key_status(api_key_override)
    if not ok:
        return None, msg
    key, _ = _resolve_api_key(api_key_override)
    try:
        return genai.Client(api_key=key), ""
    except Exception as exc:
        return None, f"❌ 初始化 Gemini 連線用戶端失敗：{exc}"


def _format_api_error(exc: Exception) -> str:
    err_text = str(exc)
    lowered = err_text.lower()

    if isinstance(exc, genai_errors.APIError):
        code = getattr(exc, "code", None)
        if code in (401, 403) or "api key" in lowered or "permission" in lowered:
            return (
                "❌ Gemini API 金鑰驗證失敗或權限不足（401/403）。"
                "請確認使用的 `GEMINI_API_KEY` 是否正確且尚未失效。"
            )
        if code == 429 or "quota" in lowered or "rate" in lowered or "resource_exhausted" in lowered:
            return (
                "⏳ Gemini API 目前達到呼叫頻率或免費額度上限（429），"
                "請稍候幾十秒再試，或改輸入您自己的 Gemini API 金鑰。"
            )
        if code == 404 or "not found" in lowered:
            return (
                f"❌ 找不到指定的模型 `{get_model_name()}`。"
                "請檢查 `.env` 中的 `GEMINI_MODEL` 設定（建議使用 `gemini-2.5-flash`）。"
            )
        return f"❌ Gemini API 回應異常（代碼 {code}）：{err_text}"

    if any(k in lowered for k in ("connection", "timeout", "timed out", "network", "dns", "ssl", "socket")):
        return "🌐 無法連線至 Gemini API 伺服器，請檢查網路連線狀態後再試。"

    return f"❌ 呼叫 AI 服務時發生未預期錯誤：{err_text}"


def _prepare_image(image_input: Any) -> Image.Image | None:
    if image_input is None:
        return None
    if isinstance(image_input, Image.Image):
        return image_input.convert("RGB")
    if isinstance(image_input, (str, Path)):
        return Image.open(image_input).convert("RGB")
    return Image.fromarray(image_input).convert("RGB")


def analyze_diet(
    image_input: Any,
    description: str,
    meal_type: str,
    api_key_override: str | None = None,
) -> tuple[bool, dict[str, Any] | None, str]:
    """呼叫 Gemini 多模態模型辨識餐點並以結構化 JSON 回傳營養素估算。"""
    clean_desc = (description or "").strip()
    if image_input is None and not clean_desc:
        return False, None, "⚠️ 請至少上傳「飲食照片」或輸入「飲食文字敘述」其中一項再進行 AI 分析。"

    client, client_err = _create_client(api_key_override)
    if client is None:
        return False, None, client_err

    contents: list[Any] = []
    if image_input is not None:
        try:
            pil_image = _prepare_image(image_input)
            if pil_image is not None:
                contents.append(pil_image)
        except Exception as exc:
            return False, None, f"❌ 無法讀取上傳的圖片檔案，請確認圖片格式是否正確（{exc}）。"

    prompt = (
        f"你是一位專業的台灣運動營養師。請根據使用者提供的餐點{'照片與文字描述' if (image_input is not None and clean_desc) else ('照片' if image_input is not None else '文字描述')}，"
        f"針對這份【{meal_type}】進行營養素分析與估算。\n"
        f"使用者文字敘述：{clean_desc if clean_desc else '（未提供文字，請以圖片內容為主）'}\n\n"
        "請嚴格遵守以下要求並以繁體中文回覆：\n"
        "1. 列出辨識出的所有餐點項目與約略份量。\n"
        "2. 合理估算整餐的總熱量（kcal）、蛋白質（g）、碳水化合物（g）、脂肪（g）。\n"
        "3. 提供一句簡短（約 20~45 字）且實用的單餐營養點評。\n"
        "4. 若為常見台灣餐點或便利商店／自助餐食物，請依台灣常見份量基準估算。"
    )
    contents.append(prompt)

    try:
        response = client.models.generate_content(
            model=get_model_name(),
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=DietAnalysisResult,
                temperature=0.2,
            ),
        )
    except Exception as exc:
        return False, None, _format_api_error(exc)

    try:
        parsed_obj = getattr(response, "parsed", None)
        if isinstance(parsed_obj, DietAnalysisResult):
            result = parsed_obj
        else:
            raw_text = (getattr(response, "text", None) or "").strip()
            if not raw_text:
                return False, None, "❌ AI 未回傳任何分析內容，請嘗試補充更清楚的食物描述或照片後再試一次。"
            result = DietAnalysisResult.model_validate(json.loads(raw_text))

        return (
            True,
            {
                "items": result.items,
                "calories": round(float(result.calories), 1),
                "protein_g": round(float(result.protein_g), 1),
                "carbs_g": round(float(result.carbs_g), 1),
                "fat_g": round(float(result.fat_g), 1),
                "comment": result.comment.strip(),
            },
            "✅ AI 營養素分析完成！您可先確認或微調下方數值後再儲存。",
        )
    except (json.JSONDecodeError, ValidationError, TypeError) as exc:
        return (
            False,
            None,
            f"⚠️ AI 回傳的 JSON 格式不符合預期，無法安全解析（{exc}）。請再點擊分析一次，或直接手動輸入數值儲存。",
        )


def generate_habit_report(
    summary: dict[str, Any],
    profile: dict[str, Any],
    period_label: str,
    api_key_override: str | None = None,
) -> tuple[bool, str]:
    """將週期訓練與飲食彙整數據送給 Gemini 產出結構化 Markdown 綜合評估報告。"""
    if summary.get("total_workout_records", 0) == 0 and summary.get("total_diet_records", 0) == 0:
        return (
            False,
            "⚠️ 該分析區間內目前沒有任何訓練或飲食紀錄。請先新增紀錄，或點擊「載入測試假資料（Demo Data）」體驗綜合評估功能。",
        )

    client, client_err = _create_client(api_key_override)
    if client is None:
        return False, client_err

    goal = profile.get("goal", "增肌（Bulking）")
    weight_kg = profile.get("weight_kg", 0)
    target_cal = profile.get("target_calories", 0)
    target_pro = profile.get("target_protein_g", 0)

    body_part_summary = "\n".join(
        f"- {part}：{info['count']} 筆紀錄，總訓練量 {info['volume']} kg"
        for part, info in summary.get("body_parts", {}).items()
        if info["count"] > 0
    ) or "- 尚無重量訓練紀錄"

    daily_cal_lines = "\n".join(
        f"- {day['date']}：熱量 {day['calories']} kcal（蛋 {day['protein_g']}g / 碳 {day['carbs_g']}g / 脂 {day['fat_g']}g）、訓練量 {day['workout_volume']} kg"
        for day in summary.get("daily_series", [])
        if day["has_diet"] or day["workout_volume"] > 0
    ) or "- 無每日明細"

    prompt = f"""你是一位結合運動科學與運動營養學的專業教練。請根據以下使用者在「{period_label}」期間的真實紀錄數據，產出一份專業、客觀且具體的繁體中文綜合評估報告。

## 使用者個人設定與目標
- 目前目標：{goal}
- 體重：{weight_kg if weight_kg > 0 else '未填寫'} kg
- 每日目標熱量：{target_cal if target_cal > 0 else '未設定'} kcal
- 每日目標蛋白質：{target_pro if target_pro > 0 else '未設定'} g

## {period_label} 統計摘要（{summary.get('start_date')} ～ {summary.get('end_date')}）
- 有運動紀錄天數：{summary.get('workout_days')} 天（共 {summary.get('total_workout_records')} 筆動作）
- 區間總訓練量：{summary.get('total_volume')} kg
- 各部位訓練分布：
{body_part_summary}

- 有飲食紀錄天數：{summary.get('diet_days')} 天（共 {summary.get('total_diet_records')} 餐）
- 平均每日攝取熱量（依有紀錄天數計算）：{summary.get('avg_calories')} kcal
- 平均每日三大營養素：蛋白質 {summary.get('avg_protein')} g、碳水化合物 {summary.get('avg_carbs')} g、脂肪 {summary.get('avg_fat')} g

## 每日執行明細
{daily_cal_lines}

## 報告格式要求（請務必使用結構化 Markdown 並完整包含以下四個章節）
1. `### 1. 整體執行表現總評`
2. `### 2. 熱量盈虧與三大營養素比例評估`（結合使用者的「{goal}」目標與蛋白質／熱量達標情況深入分析）
3. `### 3. 訓練強度、頻率與肌群均衡度檢視`（指出練得最好的部位與可能忽略的肌群或恢復問題）
4. `### 4. 下階段 3 點具體可執行調整建議`（列出 3 點明確、可量化執行的飲食或課表調整方向）

請保持語氣鼓勵且專業，直接輸出 Markdown 報告內容即可，不需寒暄前言。"""

    try:
        response = client.models.generate_content(
            model=get_model_name(),
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.4),
        )
        report_text = (getattr(response, "text", None) or "").strip()
        if not report_text:
            return False, "❌ AI 未能產生報告內容，請稍後再試一次。"
        return True, report_text
    except Exception as exc:
        return False, _format_api_error(exc)
