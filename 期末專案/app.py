"""健身與飲食分析系統（Fitness & Diet Analysis System）質感風多帳號 Gradio 主程式。"""

from __future__ import annotations

import inspect
import os
from datetime import date, datetime
from html import escape
from typing import Any
from uuid import uuid4

import gradio as gr
import pandas as pd

import ai_service
import analytics
import demo_data
import storage

WORKOUT_COLUMNS = [
    "紀錄 ID",
    "日期",
    "部位",
    "動作名稱",
    "重量 (kg)",
    "組數",
    "次數",
    "總訓練量 (kg)",
]

DIET_COLUMNS = [
    "紀錄 ID",
    "日期",
    "餐別",
    "餐點內容",
    "熱量 (kcal)",
    "蛋白質 (g)",
    "碳水 (g)",
    "脂肪 (g)",
    "營養點評",
]

CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600;700&family=Noto+Serif+TC:wght@600;700&display=swap');

:root, .dark {
    color-scheme: light !important;
    --bg-cream: #F7F5F0;
    --card-bg: #FFFFFF;
    --card-soft: #FCFBF8;
    --border-hairline: #E2DDD1;
    --ink-primary: #1C1B18;
    --ink-muted: #5C584F;
    --sage-deep: #2F5D50;
    --sage-hover: #23473D;
    --gold-warm: #B87B4B;
    --body-background-fill: #F7F5F0 !important;
    --body-text-color: #1C1B18 !important;
    --body-text-color-subdued: #5C584F !important;
    --background-fill-primary: #FFFFFF !important;
    --background-fill-secondary: #FAF8F4 !important;
    --block-background-fill: #FFFFFF !important;
    --block-label-text-color: #3E3B34 !important;
    --block-title-text-color: #1C1B18 !important;
    --input-background-fill: #FCFBF8 !important;
    --input-border-color: #D5CFC2 !important;
    --input-placeholder-color: #8A8478 !important;
    --table-text-color: #1C1B18 !important;
    --table-even-background-fill: #FFFFFF !important;
    --table-odd-background-fill: #FAF8F4 !important;
    --checkbox-label-text-color: #1C1B18 !important;
    --checkbox-label-background-fill: #FAF8F4 !important;
}

body, .gradio-container, .dark .gradio-container {
    background-color: var(--bg-cream) !important;
    color: var(--ink-primary) !important;
    font-family: 'Noto Sans TC', 'PingFang TC', 'Microsoft JhengHei', sans-serif !important;
}

/* 確保卡片、Markdown、輸入框與表格文字在深淺色系統下皆保持高對比深色字 */
.gradio-container .prose,
.gradio-container .prose p,
.gradio-container .prose li,
.gradio-container .prose h1,
.gradio-container .prose h2,
.gradio-container .prose h3,
.gradio-container .prose h4,
.gradio-container .prose strong,
.gradio-container label,
.gradio-container label span,
.gradio-container input,
.gradio-container textarea,
.gradio-container select,
.gradio-container table,
.gradio-container th,
.gradio-container td {
    color: var(--ink-primary) !important;
}

.gradio-container input,
.gradio-container textarea,
.gradio-container select {
    background-color: #FCFBF8 !important;
}

.gradio-container input::placeholder,
.gradio-container textarea::placeholder {
    color: #8A8478 !important;
    opacity: 1 !important;
}

.gradio-container .tab-nav button {
    color: #5C584F !important;
}

.gradio-container .tab-nav button.selected {
    color: var(--sage-deep) !important;
    border-bottom-color: var(--sage-deep) !important;
    font-weight: 700 !important;
}

.gradio-container {
    max-width: 1360px !important;
    margin: 0 auto !important;
    padding: 18px 20px 36px 20px !important;
}

/* 質感品牌頁首 */
.editorial-hero {
    background: linear-gradient(135deg, #1E2E2A 0%, #2F4B43 65%, #3B5B51 100%);
    border: 1px solid rgba(196, 139, 92, 0.35);
    border-radius: 18px;
    padding: 26px 30px;
    margin-bottom: 18px;
    box-shadow: 0 12px 32px rgba(28, 27, 24, 0.08);
    position: relative;
    overflow: hidden;
}
.editorial-hero::after {
    content: "";
    position: absolute;
    right: -40px;
    top: -40px;
    width: 220px;
    height: 220px;
    background: radial-gradient(circle, rgba(196, 139, 92, 0.22) 0%, transparent 70%);
    pointer-events: none;
}
.hero-kicker {
    font-size: 0.78rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #E3C29F !important;
    font-weight: 600;
    margin-bottom: 6px;
}
.editorial-hero h1 {
    font-family: 'Noto Serif TC', 'Noto Sans TC', serif !important;
    font-size: 1.85rem !important;
    font-weight: 700 !important;
    color: #FAF8F5 !important;
    margin: 0 0 6px 0 !important;
    letter-spacing: 0.02em;
}
.editorial-hero p {
    color: #D7E0DC !important;
    font-size: 0.94rem !important;
    margin: 0 !important;
}

/* 登入頁專屬特色卡片 */
.auth-wrapper {
    max-width: 980px;
    margin: 12px auto 0 auto;
}
.auth-card {
    background: var(--card-bg) !important;
    border: 1px solid var(--border-hairline) !important;
    border-radius: 18px !important;
    padding: 24px 26px !important;
    box-shadow: 0 10px 30px rgba(28, 27, 24, 0.05) !important;
}
.feature-pill-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 12px;
    margin: 14px 0 20px 0;
}
.feature-pill {
    background: var(--card-bg);
    border: 1px solid var(--border-hairline);
    border-left: 3px solid var(--sage-deep);
    border-radius: 12px;
    padding: 14px 16px;
}
.feature-pill-title {
    font-weight: 700;
    font-size: 0.92rem;
    color: var(--ink-primary);
    margin-bottom: 4px;
}
.feature-pill-desc {
    font-size: 0.82rem;
    color: var(--ink-muted);
    line-height: 1.45;
}

/* 使用者頂部狀態條 */
.user-banner {
    background: var(--card-bg);
    border: 1px solid var(--border-hairline);
    border-radius: 14px;
    padding: 10px 16px;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 2px 10px rgba(28, 27, 24, 0.03);
}
.user-badge {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 0.92rem;
    color: var(--ink-primary);
}
.user-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: var(--sage-deep);
    display: inline-block;
}
.user-tag {
    background: #EEF3F1;
    color: var(--sage-deep);
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
}

/* 側欄卡片與統計 KPI 卡 */
.studio-card {
    background: var(--card-bg) !important;
    border: 1px solid var(--border-hairline) !important;
    border-radius: 16px !important;
    padding: 16px !important;
    margin-bottom: 12px !important;
    box-shadow: 0 4px 16px rgba(28, 27, 24, 0.03) !important;
}
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 12px;
    margin: 8px 0 16px 0;
}
.kpi-card {
    background: var(--card-bg);
    border: 1px solid var(--border-hairline);
    border-top: 3px solid var(--sage-deep);
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: 0 4px 14px rgba(28, 27, 24, 0.03);
}
.kpi-card.gold-top {
    border-top-color: var(--gold-warm);
}
.kpi-label {
    font-size: 0.8rem;
    color: var(--ink-muted);
    letter-spacing: 0.02em;
    margin-bottom: 6px;
}
.kpi-value {
    font-size: 1.38rem;
    font-weight: 700;
    color: var(--ink-primary);
    font-variant-numeric: tabular-nums;
}
.kpi-sub {
    font-size: 0.78rem;
    color: var(--sage-deep);
    margin-top: 4px;
}

.report-box {
    border: 1px solid var(--border-hairline);
    border-left: 4px solid var(--gold-warm);
    border-radius: 14px;
    padding: 20px 24px;
    background: var(--card-bg);
    min-height: 180px;
    line-height: 1.7;
}

/* 按鈕與下拉選單微調 */
button.primary {
    background: var(--sage-deep) !important;
    border-color: var(--sage-deep) !important;
    color: #FFFFFF !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}
button.primary:hover {
    background: var(--sage-hover) !important;
    transform: translateY(-1px);
}
button.secondary {
    border-radius: 10px !important;
    border: 1px solid var(--border-hairline) !important;
    background: var(--card-soft) !important;
    color: var(--ink-primary) !important;
}
button.stop {
    background: #B91C1C !important;
    border-color: #B91C1C !important;
    color: #FFFFFF !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}
.gradio-container ul.options,
.gradio-container ul.options li,
.gradio-container .dropdown-content,
.gradio-container .accordion-button {
    background-color: #FFFFFF !important;
    color: var(--ink-primary) !important;
}
.gradio-container ul.options li:hover,
.gradio-container ul.options li.active {
    background-color: #EEF3F1 !important;
    color: var(--sage-deep) !important;
}
"""


def _today_str() -> str:
    return date.today().isoformat()


def _get_username(user_state: dict[str, Any] | None) -> str:
    if isinstance(user_state, dict) and user_state.get("username"):
        return str(user_state["username"])
    return "default"


def _require_user(user_state: dict[str, Any] | None) -> tuple[bool, str]:
    if not isinstance(user_state, dict) or not user_state.get("username"):
        return False, "⚠️ 請先登入或註冊帳號後再進行操作。"
    return True, str(user_state["username"])


def _validate_date_str(date_str: str) -> tuple[bool, str]:
    cleaned = (date_str or "").strip()
    if not cleaned:
        return True, _today_str()
    try:
        datetime.strptime(cleaned, "%Y-%m-%d")
        return True, cleaned
    except ValueError:
        return False, "⚠️ 日期格式錯誤，請使用 `YYYY-MM-DD` 格式（例如：`2026-12-22`）。"


def _extract_selected_id(table_data: Any, evt: gr.SelectData) -> str:
    """從 Gradio Dataframe 點擊事件安全擷取第一欄紀錄 ID。"""
    if evt is None or evt.index is None:
        return ""
    row_idx = evt.index[0] if isinstance(evt.index, (list, tuple)) else evt.index
    try:
        if isinstance(table_data, pd.DataFrame):
            if 0 <= row_idx < len(table_data):
                return str(table_data.iloc[row_idx, 0])
        elif isinstance(table_data, dict) and "data" in table_data:
            rows = table_data["data"]
            if 0 <= row_idx < len(rows):
                return str(rows[row_idx][0])
        elif isinstance(table_data, list) and 0 <= row_idx < len(table_data):
            return str(table_data[row_idx][0])
    except Exception:
        return ""
    return ""


def _workouts_to_df(records: list[dict[str, Any]]) -> pd.DataFrame:
    rows = [
        [
            r.get("id", ""),
            r.get("date", ""),
            r.get("body_part", ""),
            r.get("exercise", ""),
            r.get("weight_kg", 0),
            r.get("sets", 0),
            r.get("reps", 0),
            r.get("total_volume", 0),
        ]
        for r in records
    ]
    return pd.DataFrame(rows, columns=WORKOUT_COLUMNS)


def _diets_to_df(records: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for r in records:
        items = r.get("items") or []
        items_text = "、".join(items) if items else r.get("description", "")
        rows.append(
            [
                r.get("id", ""),
                r.get("date", ""),
                r.get("meal_type", ""),
                items_text,
                r.get("calories", 0),
                r.get("protein_g", 0),
                r.get("carbs_g", 0),
                r.get("fat_g", 0),
                r.get("comment", ""),
            ]
        )
    return pd.DataFrame(rows, columns=DIET_COLUMNS)


def _build_user_banner_html(user_state: dict[str, Any] | None) -> str:
    if not isinstance(user_state, dict) or not user_state.get("username"):
        return ""
    display = escape(str(user_state.get("display_name") or user_state["username"]))
    uname = escape(str(user_state["username"]))
    return f"""
    <div class="user-banner">
      <div class="user-badge">
        <span class="user-dot"></span>
        <span>歡迎回來，<strong>{display}</strong></span>
        <span class="user-tag">@{uname}</span>
      </div>
      <div style="font-size: 0.82rem; color: #6E6A61;">
        個人專屬雲端空間 · 訓練與飲食資料獨立保存
      </div>
    </div>
    """


def _build_daily_diet_cards(record_date: str, username: str) -> str:
    summary = storage.summarize_daily_diets(record_date, username=username)
    profile = storage.load_profile(username)
    target_cal = float(profile.get("target_calories", 0) or 0)
    target_pro = float(profile.get("target_protein_g", 0) or 0)

    cal_sub = (
        f"目標 {int(target_cal)} kcal（達成 {summary['calories'] / target_cal * 100:.0f}%）"
        if target_cal > 0
        else f"共 {summary['meal_count']} 筆紀錄"
    )
    pro_sub = (
        f"目標 {int(target_pro)} g（達成 {summary['protein_g'] / target_pro * 100:.0f}%）"
        if target_pro > 0
        else "蛋白質累計"
    )

    return f"""
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">📅 {escape(record_date)} 累計熱量</div>
        <div class="kpi-value">{summary['calories']:,.0f} kcal</div>
        <div class="kpi-sub">{escape(cal_sub)}</div>
      </div>
      <div class="kpi-card gold-top">
        <div class="kpi-label">🥩 蛋白質累計</div>
        <div class="kpi-value">{summary['protein_g']:.1f} g</div>
        <div class="kpi-sub">{escape(pro_sub)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">🍚 碳水化合物累計</div>
        <div class="kpi-value">{summary['carbs_g']:.1f} g</div>
        <div class="kpi-sub">本日已記錄 {summary['meal_count']} 餐</div>
      </div>
      <div class="kpi-card gold-top">
        <div class="kpi-label">🥑 脂肪累計</div>
        <div class="kpi-value">{summary['fat_g']:.1f} g</div>
        <div class="kpi-sub">三大營養素追蹤</div>
      </div>
    </div>
    """


def _build_period_kpi_cards(summary: dict[str, Any], profile: dict[str, Any]) -> str:
    target_cal = float(profile.get("target_calories", 0) or 0)
    target_pro = float(profile.get("target_protein_g", 0) or 0)
    avg_cal = summary.get("avg_calories", 0)
    avg_pro = summary.get("avg_protein", 0)

    if summary.get("diet_days", 0) > 0 and target_cal > 0:
        diff = avg_cal - target_cal
        diff_sign = "+" if diff >= 0 else ""
        cal_sub = f"與目標差距 {diff_sign}{diff:.0f} kcal/日"
    else:
        cal_sub = f"共 {summary.get('diet_days', 0)} 天有飲食紀錄"

    if summary.get("diet_days", 0) > 0 and target_pro > 0:
        pro_sub = f"目標 {int(target_pro)} g（達標 {avg_pro / target_pro * 100:.0f}%）"
    else:
        pro_sub = "每日平均三大營養素"

    return f"""
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">🏋️ 訓練天數</div>
        <div class="kpi-value">{summary['workout_days']} 天</div>
        <div class="kpi-sub">共 {summary['total_workout_records']} 筆訓練動作</div>
      </div>
      <div class="kpi-card gold-top">
        <div class="kpi-label">🔥 區間總訓練量</div>
        <div class="kpi-value">{summary['total_volume']:,.0f} kg</div>
        <div class="kpi-sub">重量 × 組數 × 次數總和</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">🍽️ 平均每日熱量</div>
        <div class="kpi-value">{avg_cal:,.0f} kcal</div>
        <div class="kpi-sub">{escape(cal_sub)}</div>
      </div>
      <div class="kpi-card gold-top">
        <div class="kpi-label">🧬 平均每日營養素</div>
        <div class="kpi-value">蛋 {avg_pro:.0f}g / 碳 {summary['avg_carbs']:.0f}g / 脂 {summary['avg_fat']:.0f}g</div>
        <div class="kpi-sub">{escape(pro_sub)}</div>
      </div>
    </div>
    """


def _period_label_to_days(period_label: str) -> int:
    return 30 if "30" in (period_label or "") else 7


def _hydrate_workspace(
    session_user: dict[str, Any],
    diet_date: str,
    period_label: str,
    api_key_override: str,
):
    """登入或切換帳號後，一次載入該使用者的所有介面資料與圖表。"""
    uname = session_user["username"]
    profile = storage.load_profile(uname)
    workouts = storage.load_workouts(uname)
    ok_d, clean_diet_date = _validate_date_str(diet_date)
    if not ok_d:
        clean_diet_date = _today_str()
    daily_diets = storage.get_diets_by_date(clean_diet_date, username=uname)
    summary = analytics.compute_period_summary(_period_label_to_days(period_label), username=uname)
    _, api_msg = ai_service.get_api_key_status(api_key_override)

    return (
        session_user,
        gr.update(visible=False),   # auth_view
        gr.update(visible=True),    # main_view
        _build_user_banner_html(session_user),
        profile["goal"],
        profile["weight_kg"],
        profile["target_calories"],
        profile["target_protein_g"],
        _workouts_to_df(workouts),
        f"📋 目前共有 **{len(workouts)}** 筆訓練紀錄（點擊任一列可自動帶入刪除 ID）。",
        _build_daily_diet_cards(clean_diet_date, uname),
        _diets_to_df(daily_diets),
        _build_period_kpi_cards(summary, profile),
        analytics.create_calorie_trend_chart(summary, profile),
        analytics.create_body_part_chart(summary),
        analytics.create_macro_ratio_chart(summary),
        api_msg,
        "",  # 清空登入/註冊訊息
        "",  # 清空 profile_status
        "",  # 清空 demo_status
        "點擊上方按鈕後，系統將彙整所選區間內的訓練與飲食數據，結合您的增肌／減脂目標產出結構化分析報告。",
    )


# --- 帳號系統事件 ---

def on_login(username: str, password: str, diet_date: str, period_label: str, api_key_override: str):
    ok, msg, session_user = storage.authenticate_user(username, password)
    if not ok or session_user is None:
        return (
            None,
            gr.update(visible=True),
            gr.update(visible=False),
            *[gr.update()] * 14,
            msg,
            *[gr.update()] * 3,
        )
    return _hydrate_workspace(session_user, diet_date, period_label, api_key_override)


def on_register(
    username: str,
    display_name: str,
    password: str,
    confirm_password: str,
    diet_date: str,
    period_label: str,
    api_key_override: str,
):
    if (password or "") != (confirm_password or ""):
        return (
            None,
            gr.update(visible=True),
            gr.update(visible=False),
            *[gr.update()] * 14,
            "⚠️ 兩次輸入的密碼不一致，請重新確認。",
            *[gr.update()] * 3,
        )
    ok, msg, session_user = storage.register_user(username, password, display_name)
    if not ok or session_user is None:
        return (
            None,
            gr.update(visible=True),
            gr.update(visible=False),
            *[gr.update()] * 14,
            msg,
            *[gr.update()] * 3,
        )
    return _hydrate_workspace(session_user, diet_date, period_label, api_key_override)


def on_quick_guest_demo(diet_date: str, period_label: str, api_key_override: str):
    """一鍵建立獨立體驗帳號、自動載入 14 天假資料並登入。"""
    guest_username = f"guest_{uuid4().hex[:6]}"
    guest_pass = uuid4().hex[:8]
    ok, _, session_user = storage.register_user(
        guest_username,
        guest_pass,
        display_name="體驗訪客",
    )
    if not ok or session_user is None:
        return (
            None,
            gr.update(visible=True),
            gr.update(visible=False),
            *[gr.update()] * 14,
            "❌ 無法建立體驗帳號，請改用手動註冊。",
            *[gr.update()] * 3,
        )
    demo_data.load_demo_data(username=session_user["username"])
    result = list(_hydrate_workspace(session_user, diet_date, period_label, api_key_override))
    result[-2] = f"🎉 已為您建立專屬體驗帳號 `@{guest_username}` 並載入 14 天模擬資料！"
    return tuple(result)


def on_logout():
    return (
        None,
        gr.update(visible=True),
        gr.update(visible=False),
        "",
        "",
        "👋 您已安全登出帳號。",
    )


# --- 個人設定與業務事件 ---

def on_save_profile(
    user_state: dict[str, Any] | None,
    goal: str,
    weight_kg: float,
    target_calories: float,
    target_protein_g: float,
    diet_date: str,
    period_label: str,
):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return uname_or_err, gr.update(), gr.update(), gr.update()

    profile = storage.save_profile(
        goal, weight_kg, target_calories, target_protein_g, username=uname_or_err
    )
    ok_date, clean_diet_date = _validate_date_str(diet_date)
    if not ok_date:
        clean_diet_date = _today_str()
    diet_cards = _build_daily_diet_cards(clean_diet_date, uname_or_err)

    days = _period_label_to_days(period_label)
    summary = analytics.compute_period_summary(days, username=uname_or_err)
    period_cards = _build_period_kpi_cards(summary, profile)
    cal_fig = analytics.create_calorie_trend_chart(summary, profile)
    msg = (
        f"✅ 已儲存個人目標：**{profile['goal']}**｜"
        f"體重 `{profile['weight_kg']} kg`｜"
        f"目標熱量 `{profile['target_calories']} kcal`｜"
        f"目標蛋白質 `{profile['target_protein_g']} g`"
    )
    return msg, diet_cards, period_cards, cal_fig


def on_calc_volume_preview(weight_kg: float, sets: float, reps: float) -> str:
    w = max(0.0, float(weight_kg or 0))
    s = max(0, int(sets or 0))
    r = max(0, int(reps or 0))
    return f"📊 預估單項總訓練量：**{round(w * s * r, 1):,.1f} kg**（{w} kg × {s} 組 × {r} 次）"


def on_add_workout(
    user_state: dict[str, Any] | None,
    record_date: str,
    body_part: str,
    exercise: str,
    weight_kg: float,
    sets: float,
    reps: float,
    filter_date: str,
    filter_part: str,
    period_label: str,
):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return uname_or_err, gr.update(), gr.update(), gr.update(), gr.update()

    ok_date, date_or_err = _validate_date_str(record_date)
    if not ok_date:
        return date_or_err, gr.update(), gr.update(), gr.update(), gr.update()

    if not (exercise or "").strip():
        return "⚠️ 請輸入「動作名稱」（例如：槓鈴臥推、深蹲）。", gr.update(), gr.update(), gr.update(), gr.update()

    if (sets or 0) < 1 or (reps or 0) < 1:
        return "⚠️ 「組數」與「每組次數」皆須大於或等於 1。", gr.update(), gr.update(), gr.update(), gr.update()

    record = storage.add_workout(
        record_date=date_or_err,
        body_part=body_part,
        exercise=exercise,
        weight_kg=float(weight_kg or 0),
        sets=int(sets),
        reps=int(reps),
        username=uname_or_err,
    )

    filtered = storage.filter_workouts(filter_date, filter_part, username=uname_or_err)
    summary = analytics.compute_period_summary(_period_label_to_days(period_label), username=uname_or_err)
    profile = storage.load_profile(uname_or_err)

    return (
        f"✅ 已新增訓練紀錄：**{record['date']} {record['body_part']} - {record['exercise']}**（總訓練量 `{record['total_volume']:,.1f} kg`）",
        _workouts_to_df(filtered),
        _build_period_kpi_cards(summary, profile),
        analytics.create_body_part_chart(summary),
        "",
    )


def on_filter_workouts(user_state: dict[str, Any] | None, filter_date: str, filter_part: str):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return uname_or_err, gr.update()
    cleaned = (filter_date or "").strip()
    if cleaned:
        ok, err = _validate_date_str(cleaned)
        if not ok:
            return err, gr.update()
    records = storage.filter_workouts(cleaned, filter_part, username=uname_or_err)
    return f"🔍 目前顯示 **{len(records)}** 筆訓練紀錄。", _workouts_to_df(records)


def on_reset_workout_filter(user_state: dict[str, Any] | None):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return "", "全部", uname_or_err, gr.update()
    records = storage.load_workouts(uname_or_err)
    return "", "全部", f"📋 已顯示全部 **{len(records)}** 筆訓練紀錄。", _workouts_to_df(records)


def on_delete_workout(
    user_state: dict[str, Any] | None,
    workout_id: str,
    filter_date: str,
    filter_part: str,
    period_label: str,
):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return uname_or_err, gr.update(), gr.update(), gr.update(), ""

    target_id = (workout_id or "").strip()
    if not target_id:
        return "⚠️ 請先點擊表格任一列或輸入欲刪除的「紀錄 ID」。", gr.update(), gr.update(), gr.update(), ""

    deleted = storage.delete_workout(target_id, username=uname_or_err)
    if not deleted:
        return f"⚠️ 找不到紀錄 ID `{target_id}`，請確認後重試。", gr.update(), gr.update(), gr.update(), target_id

    records = storage.filter_workouts(filter_date, filter_part, username=uname_or_err)
    summary = analytics.compute_period_summary(_period_label_to_days(period_label), username=uname_or_err)
    profile = storage.load_profile(uname_or_err)
    return (
        f"🗑️ 已刪除訓練紀錄 `{target_id}`。",
        _workouts_to_df(records),
        _build_period_kpi_cards(summary, profile),
        analytics.create_body_part_chart(summary),
        "",
    )


def on_analyze_diet(
    image_path: Any,
    description: str,
    meal_type: str,
    api_key_override: str,
):
    ok, result, msg = ai_service.analyze_diet(
        image_path, description, meal_type, api_key_override=api_key_override
    )
    if not ok or result is None:
        return (
            msg,
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
        )

    items_str = "\n".join(result["items"])
    return (
        msg,
        items_str,
        result["calories"],
        result["protein_g"],
        result["carbs_g"],
        result["fat_g"],
        result["comment"],
    )


def on_save_diet(
    user_state: dict[str, Any] | None,
    record_date: str,
    meal_type: str,
    description: str,
    image_path: Any,
    items_text: str,
    calories: float,
    protein_g: float,
    carbs_g: float,
    fat_g: float,
    comment: str,
    period_label: str,
):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return uname_or_err, gr.update(), gr.update(), gr.update(), gr.update(), gr.update()

    ok_date, date_or_err = _validate_date_str(record_date)
    if not ok_date:
        return date_or_err, gr.update(), gr.update(), gr.update(), gr.update(), gr.update()

    raw_items = (items_text or "").replace("、", "\n").replace(",", "\n").splitlines()
    items = [line.strip() for line in raw_items if line.strip()]
    if not items and (description or "").strip():
        items = [(description or "").strip()]
    if not items and float(calories or 0) <= 0:
        return (
            "⚠️ 請先進行「AI 分析營養素」或填寫餐點項目與熱量數值後再儲存。",
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
        )

    record = storage.add_diet(
        record_date=date_or_err,
        meal_type=meal_type,
        items=items,
        calories=float(calories or 0),
        protein_g=float(protein_g or 0),
        carbs_g=float(carbs_g or 0),
        fat_g=float(fat_g or 0),
        comment=comment or "",
        description=description or "",
        has_image=image_path is not None,
        username=uname_or_err,
    )

    daily_records = storage.get_diets_by_date(date_or_err, username=uname_or_err)
    daily_cards = _build_daily_diet_cards(date_or_err, uname_or_err)

    summary = analytics.compute_period_summary(_period_label_to_days(period_label), username=uname_or_err)
    profile = storage.load_profile(uname_or_err)

    return (
        f"✅ 已儲存 **{record['date']} {record['meal_type']}**（{record['calories']:.0f} kcal）至飲食紀錄！",
        daily_cards,
        _diets_to_df(daily_records),
        _build_period_kpi_cards(summary, profile),
        analytics.create_calorie_trend_chart(summary, profile),
        analytics.create_macro_ratio_chart(summary),
    )


def on_change_diet_date(user_state: dict[str, Any] | None, record_date: str):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return uname_or_err, gr.update(), gr.update()

    ok_date, date_or_err = _validate_date_str(record_date)
    if not ok_date:
        return date_or_err, gr.update(), gr.update()
    daily_records = storage.get_diets_by_date(date_or_err, username=uname_or_err)
    return (
        f"📅 已切換顯示 **{date_or_err}** 的飲食紀錄（共 {len(daily_records)} 筆）。",
        _build_daily_diet_cards(date_or_err, uname_or_err),
        _diets_to_df(daily_records),
    )


def on_delete_diet(
    user_state: dict[str, Any] | None,
    diet_id: str,
    record_date: str,
    period_label: str,
):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return uname_or_err, gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), ""

    target_id = (diet_id or "").strip()
    if not target_id:
        return "⚠️ 請先點擊飲食表格任一列或輸入欲刪除的「紀錄 ID」。", gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), ""

    deleted = storage.delete_diet(target_id, username=uname_or_err)
    if not deleted:
        return f"⚠️ 找不到飲食紀錄 ID `{target_id}`，請確認後重試。", gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), target_id

    ok_date, clean_date = _validate_date_str(record_date)
    if not ok_date:
        clean_date = _today_str()

    daily_records = storage.get_diets_by_date(clean_date, username=uname_or_err)
    summary = analytics.compute_period_summary(_period_label_to_days(period_label), username=uname_or_err)
    profile = storage.load_profile(uname_or_err)
    return (
        f"🗑️ 已刪除飲食紀錄 `{target_id}`。",
        _build_daily_diet_cards(clean_date, uname_or_err),
        _diets_to_df(daily_records),
        _build_period_kpi_cards(summary, profile),
        analytics.create_calorie_trend_chart(summary, profile),
        analytics.create_macro_ratio_chart(summary),
        "",
    )


def on_refresh_analytics(user_state: dict[str, Any] | None, period_label: str):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return gr.update(), gr.update(), gr.update(), gr.update()

    days = _period_label_to_days(period_label)
    summary = analytics.compute_period_summary(days, username=uname_or_err)
    profile = storage.load_profile(uname_or_err)
    return (
        _build_period_kpi_cards(summary, profile),
        analytics.create_calorie_trend_chart(summary, profile),
        analytics.create_body_part_chart(summary),
        analytics.create_macro_ratio_chart(summary),
    )


def on_generate_ai_report(
    user_state: dict[str, Any] | None,
    period_label: str,
    api_key_override: str,
) -> str:
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return f"### ⚠️ 請先登入\n\n{uname_or_err}"

    days = _period_label_to_days(period_label)
    summary = analytics.compute_period_summary(days, username=uname_or_err)
    profile = storage.load_profile(uname_or_err)
    ok, report = ai_service.generate_habit_report(
        summary, profile, period_label, api_key_override=api_key_override
    )
    if not ok:
        return f"### ⚠️ 無法產出報告\n\n{report}"
    return report


def on_load_demo_data(
    user_state: dict[str, Any] | None,
    diet_date: str,
    period_label: str,
):
    ok_u, uname_or_err = _require_user(user_state)
    if not ok_u:
        return (uname_or_err, *[gr.update()] * 11)

    profile, w_count, d_count = demo_data.load_demo_data(username=uname_or_err)
    ok_date, clean_diet_date = _validate_date_str(diet_date)
    if not ok_date:
        clean_diet_date = _today_str()

    all_workouts = storage.load_workouts(uname_or_err)
    daily_diets = storage.get_diets_by_date(clean_diet_date, username=uname_or_err)
    summary = analytics.compute_period_summary(_period_label_to_days(period_label), username=uname_or_err)

    status_msg = (
        f"🎉 已為帳號 `@{uname_or_err}` 載入過去 14 天模擬資料！"
        f"共寫入 **{w_count} 筆訓練紀錄**與 **{d_count} 筆飲食紀錄**。"
    )
    return (
        status_msg,
        profile["goal"],
        profile["weight_kg"],
        profile["target_calories"],
        profile["target_protein_g"],
        _workouts_to_df(all_workouts),
        _build_daily_diet_cards(clean_diet_date, uname_or_err),
        _diets_to_df(daily_diets),
        _build_period_kpi_cards(summary, profile),
        analytics.create_calorie_trend_chart(summary, profile),
        analytics.create_body_part_chart(summary),
        analytics.create_macro_ratio_chart(summary),
    )


def on_apply_session_api_key(custom_key: str) -> tuple[str, str]:
    cleaned = (custom_key or "").strip()
    _, msg = ai_service.get_api_key_status(cleaned)
    return cleaned, msg


def on_refresh_api_status(api_key_override: str) -> str:
    _, msg = ai_service.get_api_key_status(api_key_override)
    return msg


def build_app() -> tuple[gr.Blocks, gr.Theme, str]:
    """建構質感風多使用者 Gradio Blocks 應用程式。"""
    storage.ensure_data_files("default")
    today = _today_str()
    _, initial_api_msg = ai_service.get_api_key_status()

    theme = gr.themes.Soft(
        primary_hue="emerald",
        secondary_hue="stone",
        neutral_hue="stone",
    ).set(
        body_background_fill="#F7F5F0",
        body_background_fill_dark="#F7F5F0",
        body_text_color="#1C1B18",
        body_text_color_dark="#1C1B18",
        body_text_color_subdued="#5C584F",
        body_text_color_subdued_dark="#5C584F",
        background_fill_primary="#FFFFFF",
        background_fill_primary_dark="#FFFFFF",
        background_fill_secondary="#FAF8F4",
        background_fill_secondary_dark="#FAF8F4",
        block_background_fill="#FFFFFF",
        block_background_fill_dark="#FFFFFF",
        block_border_color="#E2DDD1",
        block_border_color_dark="#E2DDD1",
        block_label_background_fill="#F4F0E8",
        block_label_background_fill_dark="#F4F0E8",
        block_label_text_color="#3E3B34",
        block_label_text_color_dark="#3E3B34",
        block_title_text_color="#1C1B18",
        block_title_text_color_dark="#1C1B18",
        block_info_text_color="#5C584F",
        block_info_text_color_dark="#5C584F",
        panel_background_fill="#FFFFFF",
        panel_background_fill_dark="#FFFFFF",
        panel_border_color="#E2DDD1",
        panel_border_color_dark="#E2DDD1",
        input_background_fill="#FCFBF8",
        input_background_fill_dark="#FCFBF8",
        input_background_fill_focus="#FFFFFF",
        input_background_fill_focus_dark="#FFFFFF",
        input_background_fill_hover="#FFFFFF",
        input_background_fill_hover_dark="#FFFFFF",
        input_border_color="#D5CFC2",
        input_border_color_dark="#D5CFC2",
        input_border_color_focus="#2F5D50",
        input_border_color_focus_dark="#2F5D50",
        input_placeholder_color="#8A8478",
        input_placeholder_color_dark="#8A8478",
        table_even_background_fill="#FFFFFF",
        table_even_background_fill_dark="#FFFFFF",
        table_odd_background_fill="#FAF8F4",
        table_odd_background_fill_dark="#FAF8F4",
        table_border_color="#E2DDD1",
        table_border_color_dark="#E2DDD1",
        table_text_color="#1C1B18",
        table_text_color_dark="#1C1B18",
        table_row_focus="#EEF3F1",
        table_row_focus_dark="#EEF3F1",
        checkbox_background_color="#FFFFFF",
        checkbox_background_color_dark="#FFFFFF",
        checkbox_background_color_selected="#2F5D50",
        checkbox_background_color_selected_dark="#2F5D50",
        checkbox_border_color="#B8B2A5",
        checkbox_border_color_dark="#B8B2A5",
        checkbox_label_background_fill="#FAF8F4",
        checkbox_label_background_fill_dark="#FAF8F4",
        checkbox_label_background_fill_hover="#F1EFE8",
        checkbox_label_background_fill_hover_dark="#F1EFE8",
        checkbox_label_background_fill_selected="#E7EFEA",
        checkbox_label_background_fill_selected_dark="#E7EFEA",
        checkbox_label_border_color="#DCD6C8",
        checkbox_label_border_color_dark="#DCD6C8",
        checkbox_label_border_color_selected="#2F5D50",
        checkbox_label_border_color_selected_dark="#2F5D50",
        checkbox_label_text_color="#1C1B18",
        checkbox_label_text_color_dark="#1C1B18",
        checkbox_label_text_color_selected="#1E3F36",
        checkbox_label_text_color_selected_dark="#1E3F36",
        accordion_text_color="#1C1B18",
        accordion_text_color_dark="#1C1B18",
        link_text_color="#2F5D50",
        link_text_color_dark="#2F5D50",
        button_primary_background_fill="#2F5D50",
        button_primary_background_fill_dark="#2F5D50",
        button_primary_background_fill_hover="#23473D",
        button_primary_background_fill_hover_dark="#23473D",
        button_primary_text_color="#FFFFFF",
        button_primary_text_color_dark="#FFFFFF",
        button_secondary_background_fill="#F4F1EA",
        button_secondary_background_fill_dark="#F4F1EA",
        button_secondary_background_fill_hover="#EAE4D7",
        button_secondary_background_fill_hover_dark="#EAE4D7",
        button_secondary_border_color="#D5CFC2",
        button_secondary_border_color_dark="#D5CFC2",
        button_secondary_text_color="#1C1B18",
        button_secondary_text_color_dark="#1C1B18",
        button_cancel_background_fill="#B91C1C",
        button_cancel_background_fill_dark="#B91C1C",
        button_cancel_background_fill_hover="#991B1B",
        button_cancel_background_fill_hover_dark="#991B1B",
        button_cancel_text_color="#FFFFFF",
        button_cancel_text_color_dark="#FFFFFF",
    )

    blocks_kwargs: dict[str, Any] = {"title": "ATELIER FIT · 健身與飲食分析系統"}
    if "theme" in inspect.signature(gr.Blocks.__init__).parameters:
        blocks_kwargs["theme"] = theme
        blocks_kwargs["css"] = CUSTOM_CSS

    with gr.Blocks(**blocks_kwargs) as demo:
        user_state = gr.State(value=None)
        api_key_state = gr.State(value="")

        # === 品牌質感頁首 ===
        gr.HTML(
            """
            <div class="editorial-hero">
              <div class="hero-kicker">ATELIER FIT · WELLNESS &amp; PERFORMANCE STUDIO</div>
              <h1>健身與飲食分析系統</h1>
              <p>多帳號獨立資料空間 · Gemini 多模態餐點營養解析 · 週期訓練與體態趨勢智慧評估</p>
            </div>
            """
        )

        # =====================================================================
        # 登入／註冊頁面（未登入時顯示）
        # =====================================================================
        with gr.Column(visible=True, elem_classes=["auth-wrapper"]) as auth_view:
            gr.HTML(
                """
                <div class="feature-pill-grid">
                  <div class="feature-pill">
                    <div class="feature-pill-title">🔐 專屬個人帳號空間</div>
                    <div class="feature-pill-desc">每位使用者擁有獨立的訓練紀錄、飲食日誌與目標設定，多人同時使用互不干擾。</div>
                  </div>
                  <div class="feature-pill">
                    <div class="feature-pill-title">📸 多模態 AI 營養估算</div>
                    <div class="feature-pill-desc">上傳餐點照片或輸入描述，自動辨識品項、熱量與三大營養素並給出專業短評。</div>
                  </div>
                  <div class="feature-pill">
                    <div class="feature-pill-title">📈 週期習慣深度洞察</div>
                    <div class="feature-pill-desc">視覺化呈現 7 天／30 天熱量趨勢與肌群分布，產出客製化增肌減脂建議報告。</div>
                  </div>
                </div>
                """
            )

            with gr.Column(elem_classes=["auth-card"]):
                with gr.Tabs():
                    with gr.Tab("🔑 登入帳號"):
                        login_user_input = gr.Textbox(
                            label="使用者帳號",
                            placeholder="請輸入帳號（英文字母、數字、底線或連字號）",
                        )
                        login_pass_input = gr.Textbox(
                            label="密碼",
                            type="password",
                            placeholder="請輸入密碼",
                        )
                        login_btn = gr.Button("進入我的健身空間", variant="primary")

                    with gr.Tab("✨ 註冊新帳號"):
                        reg_user_input = gr.Textbox(
                            label="設定帳號",
                            placeholder="3～24 字元英數、_ 或 -（例如：alex_fit）",
                        )
                        reg_display_input = gr.Textbox(
                            label="顯示暱稱（選填）",
                            placeholder="例如：Alex、小陳",
                        )
                        with gr.Row():
                            reg_pass_input = gr.Textbox(
                                label="設定密碼",
                                type="password",
                                placeholder="至少 4 個字元",
                            )
                            reg_confirm_input = gr.Textbox(
                                label="確認密碼",
                                type="password",
                                placeholder="再次輸入密碼",
                            )
                        register_btn = gr.Button("註冊並立即登入", variant="primary")

                auth_status_md = gr.Markdown("")
                gr.Markdown("---")
                with gr.Row():
                    quick_guest_btn = gr.Button(
                        "🚀 一鍵建立體驗帳號（自動載入 14 天模擬展示資料）",
                        variant="secondary",
                    )

        # =====================================================================
        # 主工作區（登入後顯示）
        # =====================================================================
        with gr.Column(visible=False) as main_view:
            with gr.Row():
                with gr.Column(scale=5):
                    user_banner_html = gr.HTML("")
                with gr.Column(scale=1, min_width=130):
                    logout_btn = gr.Button("🚪 登出帳號", variant="secondary")

            with gr.Row():
                # === 左側：個人目標設定與系統狀態 ===
                with gr.Column(scale=1, min_width=300):
                    with gr.Group(elem_classes=["studio-card"]):
                        gr.Markdown("### 🎯 個人目標設定")
                        goal_input = gr.Radio(
                            choices=storage.GOAL_OPTIONS,
                            value=storage.DEFAULT_PROFILE["goal"],
                            label="目前健身目標",
                        )
                        weight_input = gr.Number(
                            value=storage.DEFAULT_PROFILE["weight_kg"],
                            label="目前體重 (kg)",
                            minimum=0,
                            precision=1,
                        )
                        target_cal_input = gr.Number(
                            value=storage.DEFAULT_PROFILE["target_calories"],
                            label="每日目標熱量 (kcal)",
                            minimum=0,
                            precision=0,
                        )
                        target_pro_input = gr.Number(
                            value=storage.DEFAULT_PROFILE["target_protein_g"],
                            label="每日目標蛋白質 (g)",
                            minimum=0,
                            precision=0,
                        )
                        save_profile_btn = gr.Button("💾 儲存個人目標", variant="primary")
                        profile_status = gr.Markdown("")

                    with gr.Group(elem_classes=["studio-card"]):
                        gr.Markdown("### 🧪 展示資料工具")
                        gr.Markdown("將過去 14 天的模擬訓練與飲食紀錄匯入目前登入的帳號。")
                        load_demo_btn = gr.Button("📦 載入測試假資料（Demo Data）", variant="secondary")
                        demo_status = gr.Markdown("")

                    with gr.Group(elem_classes=["studio-card"]):
                        gr.Markdown("### 🔑 AI 連線狀態")
                        api_status_md = gr.Markdown(initial_api_msg)
                        with gr.Accordion("輸入個人 Gemini API Key（選填）", open=False):
                            custom_api_key_input = gr.Textbox(
                                label="個人 GEMINI_API_KEY（僅存於本次工作階段）",
                                type="password",
                                placeholder="若系統尚未設定共用金鑰，可貼上自己的 API Key",
                            )
                            apply_api_key_btn = gr.Button("套用金鑰設定", size="sm")
                        refresh_api_btn = gr.Button("🔄 重新檢查 .env 金鑰", size="sm")

                # === 右側：三大核心功能分頁 ===
                with gr.Column(scale=3):
                    with gr.Tabs():
                        # -----------------------------------------------------
                        # Tab 1: 每日訓練紀錄上傳
                        # -----------------------------------------------------
                        with gr.Tab("🏋️ 每日訓練紀錄"):
                            with gr.Group(elem_classes=["studio-card"]):
                                gr.Markdown("#### 新增重量／有氧訓練紀錄")
                                with gr.Row():
                                    w_date_input = gr.Textbox(
                                        value=today,
                                        label="訓練日期 (YYYY-MM-DD)",
                                        placeholder="例如 2026-12-22",
                                    )
                                    w_part_input = gr.Dropdown(
                                        choices=storage.BODY_PARTS,
                                        value="胸",
                                        label="訓練部位",
                                    )
                                    w_exercise_input = gr.Textbox(
                                        label="動作名稱",
                                        placeholder="例如：槓鈴臥推、深蹲、啞鈴划船",
                                    )

                                with gr.Row():
                                    w_weight_input = gr.Number(
                                        value=60,
                                        label="使用重量 (kg)",
                                        minimum=0,
                                        precision=1,
                                    )
                                    w_sets_input = gr.Number(
                                        value=4,
                                        label="組數 (Sets)",
                                        minimum=1,
                                        precision=0,
                                    )
                                    w_reps_input = gr.Number(
                                        value=10,
                                        label="每組次數 (Reps)",
                                        minimum=1,
                                        precision=0,
                                    )

                                w_volume_preview = gr.Markdown(on_calc_volume_preview(60, 4, 10))
                                add_workout_btn = gr.Button("➕ 新增訓練紀錄", variant="primary")
                                w_status_md = gr.Markdown("")

                            with gr.Group(elem_classes=["studio-card"]):
                                gr.Markdown("#### 📋 訓練歷史紀錄查詢與管理")
                                with gr.Row():
                                    w_filter_date = gr.Textbox(
                                        label="依日期篩選 (留空顯示全部)",
                                        placeholder="YYYY-MM-DD",
                                    )
                                    w_filter_part = gr.Dropdown(
                                        choices=["全部"] + storage.BODY_PARTS,
                                        value="全部",
                                        label="依部位篩選",
                                    )
                                    w_filter_btn = gr.Button("🔍 套用篩選", variant="secondary")
                                    w_reset_filter_btn = gr.Button("↺ 顯示全部")

                                w_filter_status = gr.Markdown("")
                                workout_table = gr.Dataframe(
                                    value=_workouts_to_df([]),
                                    headers=WORKOUT_COLUMNS,
                                    interactive=False,
                                    wrap=True,
                                )
                                with gr.Row():
                                    w_delete_id_input = gr.Textbox(
                                        label="欲刪除的訓練紀錄 ID",
                                        placeholder="點擊上方表格任一列自動帶入，或手動輸入 ID",
                                        scale=3,
                                    )
                                    w_delete_btn = gr.Button("🗑️ 刪除錯誤紀錄", variant="stop", scale=1)

                        # -----------------------------------------------------
                        # Tab 2: 每日飲食紀錄與 AI 營養分析
                        # -----------------------------------------------------
                        with gr.Tab("🥗 每日飲食與 AI 營養分析"):
                            with gr.Group(elem_classes=["studio-card"]):
                                gr.Markdown("#### 上傳餐點照片或輸入描述，由 Gemini AI 自動估算營養素")
                                with gr.Row():
                                    d_date_input = gr.Textbox(
                                        value=today,
                                        label="飲食日期 (YYYY-MM-DD)",
                                        placeholder="例如 2026-12-22",
                                    )
                                    d_meal_input = gr.Dropdown(
                                        choices=storage.MEAL_TYPES,
                                        value="午餐",
                                        label="餐別",
                                    )

                                with gr.Row():
                                    d_image_input = gr.Image(
                                        type="filepath",
                                        label="飲食照片上傳（可選，支援 JPG/PNG/WebP）",
                                        height=240,
                                    )
                                    d_desc_input = gr.Textbox(
                                        label="飲食文字敘述（可選，照片與文字至少擇一）",
                                        placeholder="例如：舒肥雞胸肉 200g、地瓜一條、無糖豆漿一杯",
                                        lines=6,
                                    )

                                analyze_diet_btn = gr.Button("🤖 AI 分析營養素", variant="primary")
                                d_analyze_status = gr.Markdown("")

                                gr.Markdown("#### ✏️ 分析結果確認與微調")
                                d_items_output = gr.Textbox(
                                    label="辨識餐點項目清單（每行一項，可自行修改）",
                                    lines=3,
                                    placeholder="AI 分析後將自動填入餐點明細...",
                                )
                                with gr.Row():
                                    d_cal_output = gr.Number(value=0, label="預估總熱量 (kcal)", minimum=0, precision=1)
                                    d_pro_output = gr.Number(value=0, label="蛋白質 (g)", minimum=0, precision=1)
                                    d_carb_output = gr.Number(value=0, label="碳水化合物 (g)", minimum=0, precision=1)
                                    d_fat_output = gr.Number(value=0, label="脂肪 (g)", minimum=0, precision=1)

                                d_comment_output = gr.Textbox(
                                    label="單餐營養點評",
                                    placeholder="AI 將提供一句簡短營養建議...",
                                )
                                save_diet_btn = gr.Button("💾 確認並儲存至飲食紀錄", variant="primary")
                                d_save_status = gr.Markdown("")

                            with gr.Group(elem_classes=["studio-card"]):
                                gr.Markdown("#### 📊 當日累計熱量與營養素總和")
                                daily_diet_cards_html = gr.HTML("")
                                diet_table = gr.Dataframe(
                                    value=_diets_to_df([]),
                                    headers=DIET_COLUMNS,
                                    interactive=False,
                                    wrap=True,
                                )
                                with gr.Row():
                                    d_delete_id_input = gr.Textbox(
                                        label="欲刪除的飲食紀錄 ID",
                                        placeholder="點擊上方表格任一列自動帶入，或手動輸入 ID",
                                        scale=3,
                                    )
                                    d_delete_btn = gr.Button("🗑️ 刪除飲食紀錄", variant="stop", scale=1)

                        # -----------------------------------------------------
                        # Tab 3: 週期性習慣綜合評估
                        # -----------------------------------------------------
                        with gr.Tab("📈 週期性習慣綜合評估"):
                            with gr.Group(elem_classes=["studio-card"]):
                                with gr.Row():
                                    period_radio = gr.Radio(
                                        choices=["最近 7 天（一週）", "最近 30 天（一個月）"],
                                        value="最近 7 天（一週）",
                                        label="選擇分析區間",
                                        scale=3,
                                    )
                                    refresh_analytics_btn = gr.Button("🔄 重新整理統計與圖表", scale=1)

                                period_kpi_html = gr.HTML("")

                                with gr.Row():
                                    calorie_plot = gr.Plot(label="每日熱量攝取趨勢")
                                    body_part_plot = gr.Plot(label="各部位訓練分布")

                                macro_plot = gr.Plot(label="三大營養素熱量佔比")

                            with gr.Group(elem_classes=["studio-card"]):
                                gr.Markdown("#### 🧠 AI 綜合習慣評估與調整建議")
                                generate_report_btn = gr.Button(
                                    "✨ 產生 AI 綜合評估報告",
                                    variant="primary",
                                )
                                report_output_md = gr.Markdown(
                                    value="點擊上方按鈕後，系統將彙整所選區間內的訓練與飲食數據，結合您的增肌／減脂目標產出結構化分析報告。",
                                    elem_classes=["report-box"],
                                )

        # === 共用輸出清單（登入／註冊／體驗帳號同步刷新工作區） ===
        auth_outputs = [
            user_state,
            auth_view,
            main_view,
            user_banner_html,
            goal_input,
            weight_input,
            target_cal_input,
            target_pro_input,
            workout_table,
            w_filter_status,
            daily_diet_cards_html,
            diet_table,
            period_kpi_html,
            calorie_plot,
            body_part_plot,
            macro_plot,
            api_status_md,
            auth_status_md,
            profile_status,
            demo_status,
            report_output_md,
        ]

        login_btn.click(
            fn=on_login,
            inputs=[login_user_input, login_pass_input, d_date_input, period_radio, api_key_state],
            outputs=auth_outputs,
        )
        login_pass_input.submit(
            fn=on_login,
            inputs=[login_user_input, login_pass_input, d_date_input, period_radio, api_key_state],
            outputs=auth_outputs,
        )
        register_btn.click(
            fn=on_register,
            inputs=[
                reg_user_input,
                reg_display_input,
                reg_pass_input,
                reg_confirm_input,
                d_date_input,
                period_radio,
                api_key_state,
            ],
            outputs=auth_outputs,
        )
        quick_guest_btn.click(
            fn=on_quick_guest_demo,
            inputs=[d_date_input, period_radio, api_key_state],
            outputs=auth_outputs,
        )
        logout_btn.click(
            fn=on_logout,
            outputs=[
                user_state,
                auth_view,
                main_view,
                login_pass_input,
                reg_pass_input,
                auth_status_md,
            ],
        )

        # 側欄事件
        save_profile_btn.click(
            fn=on_save_profile,
            inputs=[
                user_state,
                goal_input,
                weight_input,
                target_cal_input,
                target_pro_input,
                d_date_input,
                period_radio,
            ],
            outputs=[profile_status, daily_diet_cards_html, period_kpi_html, calorie_plot],
        )
        load_demo_btn.click(
            fn=on_load_demo_data,
            inputs=[user_state, d_date_input, period_radio],
            outputs=[
                demo_status,
                goal_input,
                weight_input,
                target_cal_input,
                target_pro_input,
                workout_table,
                daily_diet_cards_html,
                diet_table,
                period_kpi_html,
                calorie_plot,
                body_part_plot,
                macro_plot,
            ],
        )
        apply_api_key_btn.click(
            fn=on_apply_session_api_key,
            inputs=[custom_api_key_input],
            outputs=[api_key_state, api_status_md],
        )
        refresh_api_btn.click(
            fn=on_refresh_api_status,
            inputs=[api_key_state],
            outputs=[api_status_md],
        )

        # Tab 1 事件
        for comp in (w_weight_input, w_sets_input, w_reps_input):
            comp.change(
                fn=on_calc_volume_preview,
                inputs=[w_weight_input, w_sets_input, w_reps_input],
                outputs=[w_volume_preview],
            )
        add_workout_btn.click(
            fn=on_add_workout,
            inputs=[
                user_state,
                w_date_input,
                w_part_input,
                w_exercise_input,
                w_weight_input,
                w_sets_input,
                w_reps_input,
                w_filter_date,
                w_filter_part,
                period_radio,
            ],
            outputs=[
                w_status_md,
                workout_table,
                period_kpi_html,
                body_part_plot,
                w_exercise_input,
            ],
        )
        w_filter_btn.click(
            fn=on_filter_workouts,
            inputs=[user_state, w_filter_date, w_filter_part],
            outputs=[w_filter_status, workout_table],
        )
        w_reset_filter_btn.click(
            fn=on_reset_workout_filter,
            inputs=[user_state],
            outputs=[w_filter_date, w_filter_part, w_filter_status, workout_table],
        )
        workout_table.select(
            fn=_extract_selected_id,
            inputs=[workout_table],
            outputs=[w_delete_id_input],
        )
        w_delete_btn.click(
            fn=on_delete_workout,
            inputs=[user_state, w_delete_id_input, w_filter_date, w_filter_part, period_radio],
            outputs=[
                w_status_md,
                workout_table,
                period_kpi_html,
                body_part_plot,
                w_delete_id_input,
            ],
        )

        # Tab 2 事件
        analyze_diet_btn.click(
            fn=on_analyze_diet,
            inputs=[d_image_input, d_desc_input, d_meal_input, api_key_state],
            outputs=[
                d_analyze_status,
                d_items_output,
                d_cal_output,
                d_pro_output,
                d_carb_output,
                d_fat_output,
                d_comment_output,
            ],
        )
        save_diet_btn.click(
            fn=on_save_diet,
            inputs=[
                user_state,
                d_date_input,
                d_meal_input,
                d_desc_input,
                d_image_input,
                d_items_output,
                d_cal_output,
                d_pro_output,
                d_carb_output,
                d_fat_output,
                d_comment_output,
                period_radio,
            ],
            outputs=[
                d_save_status,
                daily_diet_cards_html,
                diet_table,
                period_kpi_html,
                calorie_plot,
                macro_plot,
            ],
        )
        d_date_input.submit(
            fn=on_change_diet_date,
            inputs=[user_state, d_date_input],
            outputs=[d_save_status, daily_diet_cards_html, diet_table],
        )
        d_date_input.blur(
            fn=on_change_diet_date,
            inputs=[user_state, d_date_input],
            outputs=[d_save_status, daily_diet_cards_html, diet_table],
        )
        diet_table.select(
            fn=_extract_selected_id,
            inputs=[diet_table],
            outputs=[d_delete_id_input],
        )
        d_delete_btn.click(
            fn=on_delete_diet,
            inputs=[user_state, d_delete_id_input, d_date_input, period_radio],
            outputs=[
                d_save_status,
                daily_diet_cards_html,
                diet_table,
                period_kpi_html,
                calorie_plot,
                macro_plot,
                d_delete_id_input,
            ],
        )

        # Tab 3 事件
        period_radio.change(
            fn=on_refresh_analytics,
            inputs=[user_state, period_radio],
            outputs=[period_kpi_html, calorie_plot, body_part_plot, macro_plot],
        )
        refresh_analytics_btn.click(
            fn=on_refresh_analytics,
            inputs=[user_state, period_radio],
            outputs=[period_kpi_html, calorie_plot, body_part_plot, macro_plot],
        )
        generate_report_btn.click(
            fn=on_generate_ai_report,
            inputs=[user_state, period_radio, api_key_state],
            outputs=[report_output_md],
        )

    return demo, theme, CUSTOM_CSS


if __name__ == "__main__":
    app, app_theme, app_css = build_app()
    launch_params = inspect.signature(app.launch).parameters
    in_hf_space = bool(os.getenv("SPACE_ID"))
    want_share = (os.getenv("GRADIO_SHARE", "true").strip().lower() == "true") and not in_hf_space

    launch_kwargs: dict[str, Any] = {
        "server_name": "0.0.0.0" if in_hf_space else "127.0.0.1",
        "server_port": int(os.getenv("PORT", "7860")),
        "inbrowser": False,
        "share": want_share,
    }
    if "theme" in launch_params:
        launch_kwargs["theme"] = app_theme
    if "css" in launch_params:
        launch_kwargs["css"] = app_css

    try:
        app.launch(**launch_kwargs)
    except Exception as exc:
        if launch_kwargs.get("share"):
            print(f"⚠️ 無法建立公開分享通道（{exc}），改為本機模式啟動...")
            launch_kwargs["share"] = False
            app.launch(**launch_kwargs)
        else:
            raise
