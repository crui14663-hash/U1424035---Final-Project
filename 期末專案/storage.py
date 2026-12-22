"""多使用者帳號管理與本地 JSON 資料存取模組。

支援使用者註冊、PBKDF2-SHA256 密碼雜湊驗證，以及依帳號隔離的
data/users/<username>/ 目錄（profile.json、workouts.json、diets.json）。
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

DATA_DIR = Path(__file__).resolve().parent / "data"
USERS_FILE = DATA_DIR / "users.json"
USER_DATA_ROOT = DATA_DIR / "users"

BODY_PARTS: list[str] = ["胸", "背", "腿", "肩", "手", "核心", "有氧", "其他"]
MEAL_TYPES: list[str] = ["早餐", "午餐", "晚餐", "點心／宵夜"]
GOAL_OPTIONS: list[str] = ["增肌（Bulking）", "減脂（Cutting）"]

DEFAULT_PROFILE: dict[str, Any] = {
    "goal": "增肌（Bulking）",
    "weight_kg": 70.0,
    "target_calories": 2600,
    "target_protein_g": 150,
}

_USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{3,24}$")


def _clone_default(default: Any) -> Any:
    if isinstance(default, dict):
        return dict(default)
    if isinstance(default, list):
        return list(default)
    return default


def _read_json(path: Path, default: Any) -> Any:
    """安全讀取 JSON 檔案，若不存在或格式錯誤則初始化並回傳預設值。"""
    if not path.exists():
        _write_json(path, default)
        return _clone_default(default)

    try:
        content = path.read_text(encoding="utf-8").strip()
        if not content:
            _write_json(path, default)
            return _clone_default(default)
        return json.loads(content)
    except (json.JSONDecodeError, OSError):
        _write_json(path, default)
        return _clone_default(default)


def _write_json(path: Path, data: Any) -> None:
    """寫入 JSON 檔案並自動建立父目錄。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _normalize_username(username: str) -> str:
    return (username or "").strip().lower()


def _user_dir(username: str) -> Path:
    clean = _normalize_username(username) or "default"
    if not _USERNAME_PATTERN.match(clean):
        clean = re.sub(r"[^a-zA-Z0-9_-]", "_", clean) or "default"
    return USER_DATA_ROOT / clean


def _user_files(username: str) -> tuple[Path, Path, Path]:
    base = _user_dir(username)
    return base / "profile.json", base / "workouts.json", base / "diets.json"


def _hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    """使用隨機鹽值與 PBKDF2-SHA256 進行密碼雜湊。"""
    salt = bytes.fromhex(salt_hex) if salt_hex else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return salt.hex(), digest.hex()


def ensure_data_files(username: str = "default") -> None:
    """確保系統根目錄與指定使用者的資料檔案皆已建立。"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    USER_DATA_ROOT.mkdir(parents=True, exist_ok=True)
    if not USERS_FILE.exists():
        _write_json(USERS_FILE, {})

    profile_file, workouts_file, diets_file = _user_files(username)
    if not profile_file.exists():
        _write_json(profile_file, DEFAULT_PROFILE)
    if not workouts_file.exists():
        _write_json(workouts_file, [])
    if not diets_file.exists():
        _write_json(diets_file, [])


def _load_users_map() -> dict[str, dict[str, Any]]:
    ensure_data_files("default")
    data = _read_json(USERS_FILE, {})
    return data if isinstance(data, dict) else {}


def register_user(
    username: str,
    password: str,
    display_name: str = "",
) -> tuple[bool, str, dict[str, Any] | None]:
    """註冊新使用者帳號並初始化專屬資料夾。"""
    clean_user = _normalize_username(username)
    if not _USERNAME_PATTERN.match(clean_user):
        return (
            False,
            "⚠️ 帳號須為 3～24 字元的英文字母、數字、底線 `_` 或連字號 `-`。",
            None,
        )
    if len(password or "") < 4:
        return False, "⚠️ 密碼長度至少需 4 個字元。", None

    users = _load_users_map()
    if clean_user in users:
        return False, f"⚠️ 帳號 `{clean_user}` 已被註冊，請換一個帳號或直接登入。", None

    salt_hex, hash_hex = _hash_password(password)
    clean_display = (display_name or "").strip() or clean_user
    user_record = {
        "username": clean_user,
        "display_name": clean_display,
        "salt": salt_hex,
        "password_hash": hash_hex,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    users[clean_user] = user_record
    _write_json(USERS_FILE, users)
    ensure_data_files(clean_user)

    session_user = {"username": clean_user, "display_name": clean_display}
    return True, f"✅ 註冊成功！歡迎加入，{clean_display}。", session_user


def authenticate_user(
    username: str,
    password: str,
) -> tuple[bool, str, dict[str, Any] | None]:
    """驗證帳號密碼，成功時回傳 session 使用者資訊。"""
    clean_user = _normalize_username(username)
    if not clean_user or not password:
        return False, "⚠️ 請輸入帳號與密碼。", None

    users = _load_users_map()
    record = users.get(clean_user)
    if not record:
        return False, "❌ 找不到此帳號，請確認帳號拼字或先註冊新帳號。", None

    _, attempt_hash = _hash_password(password, record.get("salt", ""))
    if not hmac.compare_digest(attempt_hash, record.get("password_hash", "")):
        return False, "❌ 密碼錯誤，請重新輸入。", None

    ensure_data_files(clean_user)
    session_user = {
        "username": clean_user,
        "display_name": record.get("display_name") or clean_user,
    }
    return True, f"✅ 歡迎回來，{session_user['display_name']}！", session_user


def load_profile(username: str = "default") -> dict[str, Any]:
    """讀取指定使用者的個人目標設定。"""
    ensure_data_files(username)
    profile_file, _, _ = _user_files(username)
    data = _read_json(profile_file, DEFAULT_PROFILE)
    if not isinstance(data, dict):
        data = dict(DEFAULT_PROFILE)
        _write_json(profile_file, data)

    merged = dict(DEFAULT_PROFILE)
    merged.update(data)
    return merged


def save_profile(
    goal: str,
    weight_kg: float | None,
    target_calories: float | None,
    target_protein_g: float | None,
    username: str = "default",
) -> dict[str, Any]:
    """儲存指定使用者的個人目標與基準設定。"""
    ensure_data_files(username)
    profile_file, _, _ = _user_files(username)
    profile = {
        "goal": goal if goal in GOAL_OPTIONS else GOAL_OPTIONS[0],
        "weight_kg": round(float(weight_kg or 0), 1),
        "target_calories": int(round(float(target_calories or 0))),
        "target_protein_g": int(round(float(target_protein_g or 0))),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    }
    _write_json(profile_file, profile)
    return profile


def load_workouts(username: str = "default") -> list[dict[str, Any]]:
    """讀取指定使用者的所有訓練紀錄，依日期由新到舊排序。"""
    ensure_data_files(username)
    _, workouts_file, _ = _user_files(username)
    data = _read_json(workouts_file, [])
    if not isinstance(data, list):
        data = []
        _write_json(workouts_file, data)
    return sorted(
        data,
        key=lambda item: (item.get("date", ""), item.get("created_at", "")),
        reverse=True,
    )


def add_workout(
    record_date: str,
    body_part: str,
    exercise: str,
    weight_kg: float,
    sets: int,
    reps: int,
    username: str = "default",
) -> dict[str, Any]:
    """新增單筆訓練紀錄並自動計算總訓練量。"""
    workouts = load_workouts(username)
    _, workouts_file, _ = _user_files(username)
    clean_date = (record_date or "").strip() or date.today().isoformat()
    clean_weight = round(max(0.0, float(weight_kg)), 1)
    clean_sets = max(1, int(sets))
    clean_reps = max(1, int(reps))
    total_volume = round(clean_weight * clean_sets * clean_reps, 1)

    record = {
        "id": uuid4().hex[:8],
        "date": clean_date,
        "body_part": body_part if body_part in BODY_PARTS else "其他",
        "exercise": exercise.strip(),
        "weight_kg": clean_weight,
        "sets": clean_sets,
        "reps": clean_reps,
        "total_volume": total_volume,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    workouts.append(record)
    _write_json(workouts_file, workouts)
    return record


def delete_workout(workout_id: str, username: str = "default") -> bool:
    """依紀錄 ID 刪除指定使用者的訓練紀錄。"""
    target_id = (workout_id or "").strip()
    if not target_id:
        return False
    workouts = load_workouts(username)
    _, workouts_file, _ = _user_files(username)
    remaining = [item for item in workouts if item.get("id") != target_id]
    if len(remaining) == len(workouts):
        return False
    _write_json(workouts_file, remaining)
    return True


def filter_workouts(
    date_filter: str = "",
    body_part_filter: str = "全部",
    username: str = "default",
) -> list[dict[str, Any]]:
    """依日期與部位篩選指定使用者的訓練紀錄。"""
    workouts = load_workouts(username)
    clean_date = (date_filter or "").strip()
    result = []
    for item in workouts:
        if clean_date and item.get("date") != clean_date:
            continue
        if body_part_filter and body_part_filter != "全部":
            if item.get("body_part") != body_part_filter:
                continue
        result.append(item)
    return result


def load_diets(username: str = "default") -> list[dict[str, Any]]:
    """讀取指定使用者的所有飲食紀錄，依日期由新到舊排序。"""
    ensure_data_files(username)
    _, _, diets_file = _user_files(username)
    data = _read_json(diets_file, [])
    if not isinstance(data, list):
        data = []
        _write_json(diets_file, data)
    return sorted(
        data,
        key=lambda item: (item.get("date", ""), item.get("created_at", "")),
        reverse=True,
    )


def add_diet(
    record_date: str,
    meal_type: str,
    items: list[str],
    calories: float,
    protein_g: float,
    carbs_g: float,
    fat_g: float,
    comment: str = "",
    description: str = "",
    has_image: bool = False,
    username: str = "default",
) -> dict[str, Any]:
    """新增單筆飲食與營養素紀錄。"""
    diets = load_diets(username)
    _, _, diets_file = _user_files(username)
    clean_date = (record_date or "").strip() or date.today().isoformat()
    clean_items = [str(x).strip() for x in items if str(x).strip()]

    record = {
        "id": uuid4().hex[:8],
        "date": clean_date,
        "meal_type": meal_type if meal_type in MEAL_TYPES else MEAL_TYPES[0],
        "description": description.strip(),
        "items": clean_items,
        "calories": round(max(0.0, float(calories)), 1),
        "protein_g": round(max(0.0, float(protein_g)), 1),
        "carbs_g": round(max(0.0, float(carbs_g)), 1),
        "fat_g": round(max(0.0, float(fat_g)), 1),
        "comment": comment.strip(),
        "has_image": bool(has_image),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    diets.append(record)
    _write_json(diets_file, diets)
    return record


def delete_diet(diet_id: str, username: str = "default") -> bool:
    """依紀錄 ID 刪除指定使用者的飲食紀錄。"""
    target_id = (diet_id or "").strip()
    if not target_id:
        return False
    diets = load_diets(username)
    _, _, diets_file = _user_files(username)
    remaining = [item for item in diets if item.get("id") != target_id]
    if len(remaining) == len(diets):
        return False
    _write_json(diets_file, remaining)
    return True


def get_diets_by_date(record_date: str, username: str = "default") -> list[dict[str, Any]]:
    """取得指定日期與使用者的飲食紀錄。"""
    target_date = (record_date or "").strip() or date.today().isoformat()
    return [item for item in load_diets(username) if item.get("date") == target_date]


def summarize_daily_diets(record_date: str, username: str = "default") -> dict[str, float | int]:
    """計算指定日期與使用者的累計熱量與三大營養素總和。"""
    records = get_diets_by_date(record_date, username=username)
    return {
        "meal_count": len(records),
        "calories": round(sum(float(r.get("calories", 0)) for r in records), 1),
        "protein_g": round(sum(float(r.get("protein_g", 0)) for r in records), 1),
        "carbs_g": round(sum(float(r.get("carbs_g", 0)) for r in records), 1),
        "fat_g": round(sum(float(r.get("fat_g", 0)) for r in records), 1),
    }


def replace_all_data(
    profile: dict[str, Any],
    workouts: list[dict[str, Any]],
    diets: list[dict[str, Any]],
    username: str = "default",
) -> None:
    """覆寫指定使用者的全部資料（供測試假資料匯入使用）。"""
    ensure_data_files(username)
    profile_file, workouts_file, diets_file = _user_files(username)
    _write_json(profile_file, profile)
    _write_json(workouts_file, workouts)
    _write_json(diets_file, diets)
