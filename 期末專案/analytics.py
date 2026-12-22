"""週期性統計運算與質感風 Plotly 視覺化圖表生成模組。"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import plotly.graph_objects as go

from storage import BODY_PARTS, load_diets, load_workouts

_FONT_FAMILY = "Noto Sans TC, PingFang TC, Microsoft JhengHei, sans-serif"
_INK_COLOR = "#1C1B18"
_MUTED_COLOR = "#6E6A61"
_GRID_COLOR = "#EAE6DD"
_SAGE_PRIMARY = "#2F5D50"
_SAGE_LIGHT = "#5C7C72"
_GOLD_ACCENT = "#C48B5C"


def compute_period_summary(days: int = 7, username: str = "default") -> dict[str, Any]:
    """彙整指定使用者在區間（例如 7 天或 30 天）內的訓練與飲食統計數據。"""
    days = max(1, int(days))
    end_date = date.today()
    start_date = end_date - timedelta(days=days - 1)
    start_str = start_date.isoformat()
    end_str = end_date.isoformat()

    workouts = [
        w for w in load_workouts(username)
        if start_str <= str(w.get("date", "")) <= end_str
    ]
    diets = [
        d for d in load_diets(username)
        if start_str <= str(d.get("date", "")) <= end_str
    ]

    daily_map: dict[str, dict[str, Any]] = {}
    for offset in range(days):
        d_str = (start_date + timedelta(days=offset)).isoformat()
        daily_map[d_str] = {
            "date": d_str,
            "calories": 0.0,
            "protein_g": 0.0,
            "carbs_g": 0.0,
            "fat_g": 0.0,
            "workout_volume": 0.0,
            "has_diet": False,
            "has_workout": False,
        }

    body_parts: dict[str, dict[str, Any]] = {
        part: {"count": 0, "volume": 0.0} for part in BODY_PARTS
    }

    total_volume = 0.0
    workout_dates: set[str] = set()
    for w in workouts:
        d_str = str(w.get("date", ""))
        vol = float(w.get("total_volume", 0) or 0)
        part = w.get("body_part", "其他")
        if part not in body_parts:
            part = "其他"

        total_volume += vol
        workout_dates.add(d_str)
        body_parts[part]["count"] += 1
        body_parts[part]["volume"] = round(body_parts[part]["volume"] + vol, 1)

        if d_str in daily_map:
            daily_map[d_str]["workout_volume"] = round(
                daily_map[d_str]["workout_volume"] + vol, 1
            )
            daily_map[d_str]["has_workout"] = True

    diet_dates: set[str] = set()
    total_cal = 0.0
    total_pro = 0.0
    total_carb = 0.0
    total_fat = 0.0

    for d in diets:
        d_str = str(d.get("date", ""))
        cal = float(d.get("calories", 0) or 0)
        pro = float(d.get("protein_g", 0) or 0)
        carb = float(d.get("carbs_g", 0) or 0)
        fat = float(d.get("fat_g", 0) or 0)

        diet_dates.add(d_str)
        total_cal += cal
        total_pro += pro
        total_carb += carb
        total_fat += fat

        if d_str in daily_map:
            daily_map[d_str]["calories"] = round(daily_map[d_str]["calories"] + cal, 1)
            daily_map[d_str]["protein_g"] = round(daily_map[d_str]["protein_g"] + pro, 1)
            daily_map[d_str]["carbs_g"] = round(daily_map[d_str]["carbs_g"] + carb, 1)
            daily_map[d_str]["fat_g"] = round(daily_map[d_str]["fat_g"] + fat, 1)
            daily_map[d_str]["has_diet"] = True

    diet_days_count = len(diet_dates)
    divisor = diet_days_count if diet_days_count > 0 else 1

    return {
        "days": days,
        "start_date": start_str,
        "end_date": end_str,
        "workout_days": len(workout_dates),
        "total_workout_records": len(workouts),
        "total_volume": round(total_volume, 1),
        "body_parts": body_parts,
        "diet_days": diet_days_count,
        "total_diet_records": len(diets),
        "avg_calories": round(total_cal / divisor, 1) if diet_days_count else 0.0,
        "avg_protein": round(total_pro / divisor, 1) if diet_days_count else 0.0,
        "avg_carbs": round(total_carb / divisor, 1) if diet_days_count else 0.0,
        "avg_fat": round(total_fat / divisor, 1) if diet_days_count else 0.0,
        "daily_series": [daily_map[k] for k in sorted(daily_map.keys())],
    }


def _apply_editorial_layout(fig: go.Figure, title: str, height: int = 360) -> None:
    fig.update_layout(
        title={
            "text": title,
            "x": 0.02,
            "font": {"size": 15, "color": _INK_COLOR, "family": _FONT_FAMILY},
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FCFBF8",
        font={"color": _INK_COLOR, "family": _FONT_FAMILY, "size": 12},
        height=height,
        margin={"l": 48, "r": 24, "t": 56, "b": 42},
    )


def _empty_figure(title: str, message: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 13, "color": _MUTED_COLOR, "family": _FONT_FAMILY},
    )
    _apply_editorial_layout(fig, title)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


def create_calorie_trend_chart(
    summary: dict[str, Any],
    profile: dict[str, Any],
) -> go.Figure:
    """繪製每日熱量攝取趨勢折線圖，並標示目標熱量基準線。"""
    series = summary.get("daily_series", [])
    recorded = [row for row in series if row["has_diet"]]
    if not recorded:
        return _empty_figure(
            "每日熱量攝取趨勢",
            "此區間尚無飲食紀錄，新增飲食紀錄或載入測試假資料後將顯示趨勢圖",
        )

    dates = [row["date"][5:] for row in series]
    full_dates = [row["date"] for row in series]
    calories = [row["calories"] if row["has_diet"] else None for row in series]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=calories,
            mode="lines+markers",
            name="每日攝取熱量",
            line={"color": _SAGE_PRIMARY, "width": 3, "shape": "spline"},
            marker={"size": 8, "color": "#FFFFFF", "line": {"width": 2.5, "color": _SAGE_PRIMARY}},
            fill="tozeroy",
            fillcolor="rgba(47, 93, 80, 0.08)",
            connectgaps=True,
            customdata=full_dates,
            hovertemplate="日期：%{customdata}<br>攝取熱量：%{y:.0f} kcal<extra></extra>",
        )
    )

    target_cal = float(profile.get("target_calories", 0) or 0)
    if target_cal > 0:
        fig.add_hline(
            y=target_cal,
            line_dash="dot",
            line_color=_GOLD_ACCENT,
            line_width=2,
            annotation_text=f"目標 {int(target_cal)} kcal",
            annotation_position="top right",
            annotation_font={"color": _GOLD_ACCENT, "size": 11, "family": _FONT_FAMILY},
        )

    _apply_editorial_layout(fig, "每日熱量攝取趨勢（kcal）")
    fig.update_xaxes(title_text="日期", showgrid=False, linecolor=_GRID_COLOR)
    fig.update_yaxes(title_text="熱量 (kcal)", rangemode="tozero", gridcolor=_GRID_COLOR, linecolor=_GRID_COLOR)
    fig.update_layout(hovermode="x unified")
    return fig


def create_body_part_chart(summary: dict[str, Any]) -> go.Figure:
    """繪製各訓練部位頻率長條圖（質感森林綠漸層調性）。"""
    body_parts = summary.get("body_parts", {})
    total_records = summary.get("total_workout_records", 0)
    if total_records == 0:
        return _empty_figure(
            "各部位訓練分布",
            "此區間尚無訓練紀錄，新增訓練紀錄或載入測試假資料後將顯示分布圖",
        )

    parts = list(BODY_PARTS)
    counts = [body_parts.get(p, {}).get("count", 0) for p in parts]
    volumes = [body_parts.get(p, {}).get("volume", 0.0) for p in parts]

    palette = [
        "#2F5D50", "#407163", "#5C8A7D", "#C48B5C",
        "#8D7B68", "#A4907C", "#7C9D96", "#B6B1A6",
    ]

    fig = go.Figure(
        data=[
            go.Bar(
                x=parts,
                y=counts,
                marker={"color": palette, "line": {"width": 0}},
                text=counts,
                textposition="outside",
                customdata=volumes,
                hovertemplate="部位：%{x}<br>動作紀錄：%{y} 筆<br>總訓練量：%{customdata:,.1f} kg<extra></extra>",
            )
        ]
    )

    _apply_editorial_layout(fig, "各部位訓練頻率分布（動作筆數）")
    fig.update_xaxes(title_text="訓練部位", showgrid=False, linecolor=_GRID_COLOR)
    fig.update_yaxes(
        title_text="訓練紀錄筆數",
        dtick=1,
        rangemode="tozero",
        gridcolor=_GRID_COLOR,
        linecolor=_GRID_COLOR,
    )
    return fig


def create_macro_ratio_chart(summary: dict[str, Any]) -> go.Figure:
    """繪製平均每日三大營養素熱量佔比環圈圖。"""
    if summary.get("diet_days", 0) == 0:
        return _empty_figure(
            "三大營養素熱量佔比",
            "尚無飲食紀錄可計算營養素比例",
        )

    pro_kcal = round(summary.get("avg_protein", 0) * 4, 1)
    carb_kcal = round(summary.get("avg_carbs", 0) * 4, 1)
    fat_kcal = round(summary.get("avg_fat", 0) * 9, 1)

    if pro_kcal + carb_kcal + fat_kcal <= 0:
        return _empty_figure("三大營養素熱量佔比", "熱量數值為 0，無法繪製比例圖")

    fig = go.Figure(
        data=[
            go.Pie(
                labels=["蛋白質", "碳水化合物", "脂肪"],
                values=[pro_kcal, carb_kcal, fat_kcal],
                hole=0.56,
                marker={
                    "colors": [_SAGE_PRIMARY, _SAGE_LIGHT, _GOLD_ACCENT],
                    "line": {"color": "#FFFFFF", "width": 2},
                },
                textinfo="label+percent",
                hovertemplate="%{label}：約 %{value:.0f} kcal（%{percent}）<extra></extra>",
            )
        ]
    )
    _apply_editorial_layout(fig, "平均每日三大營養素熱量佔比")
    fig.update_layout(
        margin={"l": 20, "r": 20, "t": 56, "b": 32},
        legend={"orientation": "h", "y": -0.08, "x": 0.5, "xanchor": "center"},
    )
    return fig
