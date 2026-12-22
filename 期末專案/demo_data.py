"""產生過去 14 天模擬健身與飲食資料的腳本與函式庫（支援多使用者隔離寫入）。"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any
from uuid import uuid4

from storage import replace_all_data

_WORKOUT_PLAN: list[list[tuple[str, str, float, int, int]]] = [
    [("胸", "槓鈴臥推", 65.0, 4, 8), ("胸", "上斜啞鈴臥推", 22.5, 3, 10), ("手", "滑輪三頭下壓", 25.0, 3, 12)],
    [("背", "寬握滑輪下拉", 55.0, 4, 10), ("背", "俯身槓鈴划船", 60.0, 4, 8), ("手", "啞鈴二頭彎舉", 12.5, 3, 12)],
    [("腿", "槓鈴深蹲", 85.0, 4, 8), ("腿", "羅馬尼亞硬舉", 75.0, 3, 10), ("核心", "懸垂舉腿", 0.0, 3, 12)],
    [("有氧", "跑步機慢跑 30 分鐘", 0.0, 1, 30)],
    [("肩", "坐姿啞鈴肩推", 20.0, 4, 10), ("肩", "啞鈴側平舉", 10.0, 4, 15), ("手", "錘式彎舉", 12.5, 3, 12)],
    [("胸", "機械推胸", 60.0, 4, 10), ("胸", "雙槓撐體", 72.0, 3, 10), ("核心", "繩索捲腹", 30.0, 3, 15)],
    [],
    [("背", "引體向上", 72.0, 4, 8), ("背", "坐姿水平划船", 52.5, 4, 10), ("有氧", "腳踏車間歇 20 分鐘", 0.0, 1, 20)],
    [("腿", "腿推舉 (Leg Press)", 140.0, 4, 10), ("腿", "保加利亞分腿蹲", 20.0, 3, 10), ("腿", "坐姿腿屈伸", 45.0, 3, 12)],
    [("胸", "槓鈴臥推", 67.5, 4, 8), ("胸", "蝴蝶機夾胸", 45.0, 3, 12), ("肩", "臉拉 (Face Pull)", 22.5, 4, 15)],
    [],
    [("背", "槓鈴硬舉", 100.0, 3, 6), ("背", "單臂啞鈴划船", 24.0, 3, 10), ("手", "EZ 槓二頭彎舉", 27.5, 3, 10), ("核心", "棒式支撐 (60秒)", 0.0, 3, 60)],
    [("腿", "高腳杯深蹲", 28.0, 4, 12), ("肩", "阿諾肩推", 18.0, 4, 10), ("有氧", "登階機 25 分鐘", 0.0, 1, 25)],
    [("胸", "槓鈴臥推", 70.0, 4, 8), ("胸", "上斜史密斯推胸", 50.0, 3, 10), ("手", "過頭三頭臂屈伸", 22.5, 3, 12)],
]

_MEAL_TEMPLATES: list[list[tuple[str, list[str], float, float, float, float, str, str]]] = [
    [
        ("早餐", ["全麥吐司 2 片", "水煮蛋 2 顆", "無糖豆漿 400ml"], 460, 29, 48, 16, "優質蛋白質與複合碳水兼顧，適合作為訓練日早晨能量來源。", "全麥吐司夾蛋配無糖豆漿"),
        ("午餐", ["舒肥雞胸肉 200g", "地瓜 200g", "燙青花菜 150g"], 650, 52, 72, 12, "高蛋白低脂搭配優質澱粉，非常標準的增肌減脂餐。", "雞胸肉地瓜餐盒"),
        ("點心／宵夜", ["乳清蛋白飲 1 份", "香蕉 1 根"], 240, 25, 28, 2, "訓練後快速補充蛋白質與碳水，有助於肌肉修復。", "訓後乳清配香蕉"),
        ("晚餐", ["香煎鮭魚 160g", "糙米飯 1.2 碗", "綜合時蔬 1 份"], 780, 44, 76, 30, "鮭魚富含 Omega-3 脂肪酸與優質蛋白，營養密度極高。", "鮭魚糙米飯配燙青菜"),
    ],
    [
        ("早餐", ["鮪魚蛋餅 1 份", "黑咖啡 1 杯", "茶葉蛋 1 顆"], 430, 25, 38, 18, "蛋白質尚可，建議可再搭配無糖豆漿增加蛋白攝取。", "早餐店鮪魚蛋餅加一顆茶葉蛋"),
        ("午餐", ["滷雞腿去皮便當", "白飯 1 碗", "三樣配菜"], 820, 42, 95, 26, "去皮雞腿減少多餘飽和脂肪，碳水量充足適合大肌群訓練日。", "去皮滷雞腿便當"),
        ("點心／宵夜", ["希臘優格 150g", "綜合堅果 20g", "藍莓 50g"], 260, 16, 18, 14, "兼具益生菌與健康油脂，是很棒的下午加餐選擇。", "希臘優格加堅果藍莓"),
        ("晚餐", ["牛腱肉麵 (少油)", "滷豆腐 1 塊", "燙大陸妹 1 份"], 740, 46, 82, 22, "牛肉提供豐富鐵質與肌酸前驅物，加點滷豆腐補強蛋白質很聰明。", "牛肉麵配滷豆腐與青菜"),
    ],
    [
        ("早餐", ["燕麥片 50g", "乳清蛋白 1 匙", "蘋果 1 顆"], 410, 28, 56, 7, "高纖燕麥搭配乳清蛋白，飽足感十足且油脂極低。", "蛋白燕麥粥配蘋果"),
        ("午餐", ["烤鯖魚 150g", "五穀飯 0.8 碗", "涼拌海帶芽", "味噌豆腐湯"], 680, 39, 62, 28, "鯖魚提供良好不飽和脂肪酸，份量控制得宜。", "日式鯖魚定食"),
        ("晚餐", ["嫩肩牛排 180g", "烤南瓜 150g", "生菜沙拉 (和風醬)"], 690, 48, 42, 34, "優質紅肉搭配原型澱粉南瓜，晚餐清爽不負擔。", "煎牛排配烤南瓜與沙拉"),
        ("點心／宵夜", ["毛豆 100g", "無糖優酪乳 200ml"], 220, 19, 18, 7, "植物性與乳製品雙重蛋白，適合作為低熱量宵夜。", "水煮毛豆配無糖優酪乳"),
    ],
    [
        ("早餐", ["起司豬排三明治", "鮮奶茶 (微糖)"], 540, 24, 58, 22, "熱量與碳水較高，建議下一餐選擇較清淡的高蛋白餐點。", "豬排起司三明治配鮮奶茶"),
        ("午餐", ["雙拼燒臘飯 (油雞+叉燒, 少飯)", "清炒高麗菜"], 860, 44, 88, 34, "肉量充足但醬汁與油脂偏高，可適度減少白飯或去油。", "燒臘雙拼飯少飯"),
        ("點心／宵夜", ["高蛋白棒 1 條", "拿鐵 (無糖) 1 杯"], 320, 24, 28, 12, "便利的蛋白補給，注意部分蛋白棒的糖醇或飽和脂肪含量。", "蛋白棒配無糖拿鐵"),
        ("晚餐", ["火鍋 (板腱牛 200g + 菜盤 + 烏龍麵半份)"], 760, 50, 64, 28, "原型肉片與大量蔬菜是非常優質的聚餐選擇，控制沾醬更佳。", "清湯牛肉涮涮鍋"),
    ],
]


def generate_demo_dataset() -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """建立過去 14 天的完整模擬個人設定、訓練紀錄與飲食紀錄。"""
    today = date.today()
    profile: dict[str, Any] = {
        "goal": "增肌（Bulking）",
        "weight_kg": 72.0,
        "target_calories": 2550,
        "target_protein_g": 150,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    }

    workouts: list[dict[str, Any]] = []
    diets: list[dict[str, Any]] = []

    for offset in range(14):
        current_day = today - timedelta(days=13 - offset)
        day_str = current_day.isoformat()

        for idx, (part, exercise, weight, sets, reps) in enumerate(_WORKOUT_PLAN[offset]):
            workouts.append(
                {
                    "id": uuid4().hex[:8],
                    "date": day_str,
                    "body_part": part,
                    "exercise": exercise,
                    "weight_kg": weight,
                    "sets": sets,
                    "reps": reps,
                    "total_volume": round(weight * sets * reps, 1),
                    "created_at": f"{day_str}T18:{10 + idx:02d}:00",
                }
            )

        template = _MEAL_TEMPLATES[offset % len(_MEAL_TEMPLATES)]
        calorie_scale = 0.92 if not _WORKOUT_PLAN[offset] else (1.05 if offset % 5 == 0 else 1.0)
        for idx, (meal_type, items, cal, pro, carb, fat, comment, desc) in enumerate(template):
            if not _WORKOUT_PLAN[offset] and meal_type == "點心／宵夜":
                continue
            diets.append(
                {
                    "id": uuid4().hex[:8],
                    "date": day_str,
                    "meal_type": meal_type,
                    "description": desc,
                    "items": items,
                    "calories": round(cal * calorie_scale, 1),
                    "protein_g": round(pro * calorie_scale, 1),
                    "carbs_g": round(carb * calorie_scale, 1),
                    "fat_g": round(fat * calorie_scale, 1),
                    "comment": comment,
                    "has_image": False,
                    "created_at": f"{day_str}T{8 + idx * 4:02d}:30:00",
                }
            )

    return profile, workouts, diets


def load_demo_data(username: str = "default") -> tuple[dict[str, Any], int, int]:
    """將 14 天模擬資料寫入指定使用者的本地 JSON 並回傳統計數量。"""
    profile, workouts, diets = generate_demo_dataset()
    replace_all_data(profile, workouts, diets, username=username)
    return profile, len(workouts), len(diets)


if __name__ == "__main__":
    loaded_profile, w_count, d_count = load_demo_data("default")
    print(
        f"已成功載入 14 天測試假資料！目標：{loaded_profile['goal']}，"
        f"共寫入 {w_count} 筆訓練紀錄、{d_count} 筆飲食紀錄。"
    )
