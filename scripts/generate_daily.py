import json
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
STATE_PATH = DATA_DIR / "rotation_state.json"
LATEST_PATH = DATA_DIR / "latest.json"

MODULES_PER_DAY = 5
COOLDOWN_DAYS = 180


def load_all_modules() -> list[dict]:
    files = [DATA_DIR / "pool.json"]
    files.extend(sorted(DATA_DIR.glob("pool_extra_*.json")))

    merged: list[dict] = []
    seen_ids: set[str] = set()

    for path in files:
        if not path.exists():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        modules = payload.get("modules", payload if isinstance(payload, list) else [])
        for mod in modules:
            mod_id = str(mod.get("id") or mod.get("title") or "").strip()
            if not mod_id or mod_id in seen_ids:
                continue
            seen_ids.add(mod_id)
            merged.append(mod)
    return merged


def load_state() -> dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {"history": []}  # [{"date": "2026-12-31", "ids": ["..."]}]


def pick_modules(modules: list[dict], state: dict, today_str: str) -> list[dict]:
    today = datetime.strptime(today_str, "%Y-%m-%d").date()
    cutoff = today - timedelta(days=COOLDOWN_DAYS)

    last_used: dict[str, datetime.date] = {}
    for entry in state.get("history", []):
        entry_date = datetime.strptime(entry["date"], "%Y-%m-%d").date()
        for mid in entry.get("ids", []):
            if mid not in last_used or entry_date > last_used[mid]:
                last_used[mid] = entry_date

    # 1. 優先挑從未使用過的模組
    never_used = [m for m in modules if m["id"] not in last_used]
    # 2. 再挑超過 180 天冷卻期的模組
    cooled_down = [m for m in modules if m["id"] in last_used and last_used[m["id"]] <= cutoff]
    # 3. 若題庫總數尚不足 900，按「最久未出現」排序補齊
    remaining = [m for m in modules if m["id"] in last_used and last_used[m["id"]] > cutoff]
    remaining.sort(key=lambda m: last_used[m["id"]])

    ordered = never_used + cooled_down + remaining
    return ordered[:MODULES_PER_DAY]


def main() -> None:
    today_str = datetime.now().strftime("%Y-%m-%d")
    modules = load_all_modules()
    if not modules:
        raise RuntimeError("No modules found in data/pool*.json")

    state = load_state()
    picked = pick_modules(modules, state, today_str)
    picked_ids = [m["id"] for m in picked]

    # 更新歷史紀錄（保留近 400 天避免檔案膨脹）
    history = [h for h in state.get("history", []) if h.get("date") != today_str]
    history.append({"date": today_str, "ids": picked_ids})
    history = sorted(history, key=lambda h: h["date"])[-400:]
    state["history"] = history
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

    total_pool = len(modules)
    used_180_count = len({
        mid
        for h in history
        if (datetime.now().date() - datetime.strptime(h["date"], "%Y-%m-%d").date()).days <= COOLDOWN_DAYS
        for mid in h.get("ids", [])
    })

    latest = {
        "date": today_str,
        "source": f"pool-180d-cooldown ({used_180_count}/{total_pool} in 180d)",
        "title": "每日英文 Small Talk 練習（每日自動更新版）",
        "subtitle": "固定網址自動讀取 data/latest.json · 目標 180 天不重複",
        "modules": picked,
    }
    LATEST_PATH.write_text(json.dumps(latest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {MODULES_PER_DAY} modules for {today_str} (pool={total_pool})")


if __name__ == "__main__":
    main()