import datetime
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
POOL_PATH = DATA_DIR / "pool.json"
USED_PATH = DATA_DIR / "used_ids.json"
DAILY_COUNT = 5


def load_pool() -> list[dict]:
    files = [POOL_PATH] + sorted(DATA_DIR.glob("pool_*.json"))
    merged: list[dict] = []
    seen_ids: set[str] = set()
    for p in files:
        if not p.exists():
            continue
        items = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(items, list):
            continue
        for item in items:
            mid = item.get("id")
            if mid and mid not in seen_ids:
                seen_ids.add(mid)
                merged.append(item)
    return merged


def main() -> None:
    tz_name = os.environ.get("TZ", "Asia/Taipei")
    today = datetime.datetime.now(ZoneInfo(tz_name)).date()
    today_str = today.strftime("%Y-%m-%d")

    pool = load_pool()
    if not pool:
        raise ValueError("No modules found in data/pool.json or data/pool_*.json.")

    used_ids: list[str] = []
    if USED_PATH.exists():
        loaded = json.loads(USED_PATH.read_text(encoding="utf-8"))
        if isinstance(loaded, list):
            used_ids = [str(x) for x in loaded]

    used_set = set(used_ids)
    available = [m for m in pool if m.get("id") not in used_set]

    # 剩餘不足 5 個時，先拿完剩餘再重置已用清單補齊
    selected_raw: list[dict] = list(available[:DAILY_COUNT])
    if len(selected_raw) < DAILY_COUNT:
        needed = DAILY_COUNT - len(selected_raw)
        picked_ids = {m.get("id") for m in selected_raw}
        used_ids = []
        refill = [m for m in pool if m.get("id") not in picked_ids]
        selected_raw.extend(refill[:needed])

    modules = []
    s_counter = 1
    for m_idx, raw in enumerate(selected_raw, start=1):
        mod_id = str(raw.get("id", f"mod-{m_idx}"))
        base_title = str(raw.get("title", f"主題 {m_idx}"))
        sentences = []
        for s in raw.get("sentences", []):
            sentences.append({
                "id": f"s{s_counter}",
                "tone": s.get("tone", "casual"),
                "toneLabel": s.get("toneLabel", "輕鬆自然"),
                "en": s.get("en", ""),
                "zh": s.get("zh", ""),
                "context": s.get("context", ""),
            })
            s_counter += 1

        modules.append({
            "id": mod_id,
            "title": f"{m_idx:02d} · {base_title}",
            "badge": len(sentences),
            "sentences": sentences,
            "vocab": list(raw.get("vocab", [])),
            "quiz": raw.get("quiz"),
        })
        if mod_id not in used_ids:
            used_ids.append(mod_id)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    USED_PATH.write_text(json.dumps(used_ids, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    payload = {
        "date": today_str,
        "source": f"pool-no-repeat ({len(used_ids)}/{len(pool)} used)",
        "title": "每日英文 Small Talk 練習（每日自動更新版）",
        "subtitle": "固定網址自動讀取 data/latest.json · 每日 5 主題不重複",
        "modules": modules,
    }

    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    (DATA_DIR / "latest.json").write_text(text, encoding="utf-8")
    (DATA_DIR / f"{today_str}.json").write_text(text, encoding="utf-8")
    print(f"Wrote {len(modules)} modules for {today_str} ({len(used_ids)}/{len(pool)} used).")


if __name__ == "__main__":
    main()