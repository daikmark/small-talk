import datetime
import json
import os
import random
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

BASE_MODULES = [
    {
        "id": "shows-media",
        "title": "01 · 影集與休閒",
        "badge": 3,
        "sentences": [
            {"id": "s1", "tone": "casual", "toneLabel": "輕鬆自然", "en": "Have you been binge-watching anything good lately?", "zh": "你最近有在狂追什麼好看的劇嗎？", "context": "binge-watch 指一口氣連看好幾集。"},
            {"id": "s2", "tone": "warm", "toneLabel": "溫暖親切", "en": "I got totally hooked after the first episode.", "zh": "我看完第一集就整個入迷停不下來了。", "context": "get hooked 形容被影集或書深深吸引。"},
            {"id": "s3", "tone": "pro", "toneLabel": "得體專業", "en": "No spoilers, please—I’m still catching up!", "zh": "拜託不要爆雷，我還在補進度中！", "context": "笑著提醒同事別劇透。"},
        ],
        "vocab": [
            {"word": "binge-watch", "pos": "verb", "meaning": "追劇（一口氣連看多集）", "example": "We binge-watched the whole season over the weekend."},
            {"word": "hooked", "pos": "adjective", "meaning": "著迷的、上癮的", "example": "I’m completely hooked on this new sci-fi series."},
            {"word": "spoiler", "pos": "noun", "meaning": "劇透、爆雷", "example": "Don’t worry, I won’t drop any spoilers."},
        ],
        "quiz": {
            "id": "q1",
            "prompt": "同事聊到你還沒看完的熱門影集，你想笑著說「先別爆雷，我還在追進度！」，哪一句最自然？",
            "options": [
                {"text": "A. Please do not tell me the end because I did not finish.", "correct": False, "feedback": "語氣太生硬且不夠道地。"},
                {"text": "B. No spoilers, please—I’m still catching up!", "correct": True, "feedback": "答對了！No spoilers 加上 catching up 最自然。"},
                {"text": "C. Keep the story secret from my ears.", "correct": False, "feedback": "secret 無法用來表達劇透。"},
            ],
        },
    },
    {
        "id": "coffee-breaks",
        "title": "02 · 茶水間與咖啡",
        "badge": 3,
        "sentences": [
            {"id": "s4", "tone": "casual", "toneLabel": "輕鬆自然", "en": "Running on caffeine today?", "zh": "今天是靠咖啡因撐場嗎？", "context": "早茶或咖啡機旁很自然的開場。"},
            {"id": "s5", "tone": "warm", "toneLabel": "溫暖親切", "en": "I’m grabbing a quick coffee—want anything?", "zh": "我去買杯咖啡，你要順便帶什麼嗎？", "context": "展現親切與團隊默契。"},
            {"id": "s6", "tone": "pro", "toneLabel": "得體專業", "en": "Let’s grab a cup after the sync and catch up properly.", "zh": "開完同步會我們去喝杯咖啡，再好好聊聊。", "context": "會議前後的自然過場。"},
        ],
        "vocab": [
            {"word": "caffeine", "pos": "noun", "meaning": "咖啡因", "example": "I try to avoid caffeine after 3 p.m."},
            {"word": "sync", "pos": "noun", "meaning": "同步會議、對齊進度", "example": "Let’s do a quick sync after lunch."},
            {"word": "refill", "pos": "noun/verb", "meaning": "續杯、補滿", "example": "I definitely need a coffee refill."},
        ],
        "quiz": {
            "id": "q2",
            "prompt": "想在會前問同事要不要一起買咖啡，哪一句最自然？",
            "options": [
                {"text": "A. Do you require liquid energy?", "correct": False, "feedback": "過於生硬。"},
                {"text": "B. I’m grabbing a quick coffee—want anything?", "correct": True, "feedback": "答對了！口語自然且親切。"},
                {"text": "C. Coffee is mandatory for my survival.", "correct": False, "feedback": "比較像玩笑誇飾，不適合當邀約。"},
            ],
        },
    },
    {
        "id": "weekend-plans",
        "title": "03 · 週末與旅行",
        "badge": 3,
        "sentences": [
            {"id": "s7", "tone": "warm", "toneLabel": "溫暖親切", "en": "Do you have any fun plans for the long weekend?", "zh": "連假你有安排什麼好玩的行程嗎？", "context": "週四、週五最實用的破冰句。"},
            {"id": "s8", "tone": "casual", "toneLabel": "輕鬆自然", "en": "I’m hoping to just recharge and try a new cafe.", "zh": "我打算好好充個電，順便去試一家新咖啡廳。", "context": "不想講太細的行程時很好用。"},
            {"id": "s9", "tone": "pro", "toneLabel": "得體專業", "en": "Hope you get some well-deserved rest this weekend.", "zh": "祝你這個週末能好好休息充電。", "context": "週五下班前很有禮貌的祝福。"},
        ],
        "vocab": [
            {"word": "recharge", "pos": "verb", "meaning": "充電、恢復精力", "example": "I need a quiet Sunday to recharge."},
            {"word": "itinerary", "pos": "noun", "meaning": "行程表", "example": "We haven’t locked in our itinerary yet."},
            {"word": "getaway", "pos": "noun", "meaning": "小旅行、短暫度假", "example": "We’re planning a quick weekend getaway."},
        ],
        "quiz": {
            "id": "q3",
            "prompt": "想用自然口氣問同事連假安排，哪一句最適合？",
            "options": [
                {"text": "A. State your holiday movements.", "correct": False, "feedback": "像盤問，不像聊天。"},
                {"text": "B. Do you have any fun plans for the long weekend?", "correct": True, "feedback": "答對了！親切自然。"},
                {"text": "C. Are you exiting the city limits?", "correct": False, "feedback": "過於官僚或機械。"},
            ],
        },
    },
    {
        "id": "weather-commute",
        "title": "04 · 天氣與通勤",
        "badge": 3,
        "sentences": [
            {"id": "s10", "tone": "casual", "toneLabel": "輕鬆自然", "en": "Traffic was a breeze this morning, surprisingly.", "zh": "沒想到今天早上交通出奇地順暢。", "context": "a breeze 形容非常輕鬆順暢。"},
            {"id": "s11", "tone": "warm", "toneLabel": "溫暖親切", "en": "Stay dry out there—it’s supposed to pour later.", "zh": "出門小心別淋濕了，聽說晚點會下大雨。", "context": "pour 指傾盆大雨。"},
            {"id": "s12", "tone": "pro", "toneLabel": "得體專業", "en": "The weather really snuck up on us today.", "zh": "今天這天氣變化真讓人措手不及。", "context": "sneak up on 形容突然襲來。"},
        ],
        "vocab": [
            {"word": "a breeze", "pos": "idiom", "meaning": "輕而易舉、很順暢", "example": "The drive to the office was a breeze."},
            {"word": "pour", "pos": "verb", "meaning": "傾盆大雨", "example": "Bring an umbrella; it’s pouring outside."},
            {"word": "commute", "pos": "noun/verb", "meaning": "通勤", "example": "My daily commute takes about thirty minutes."},
        ],
        "quiz": {
            "id": "q4",
            "prompt": "今天一路綠燈、沒塞車，你想跟同事說「今天上班超順」，怎麼說最道地？",
            "options": [
                {"text": "A. Traffic was a breeze this morning.", "correct": True, "feedback": "答對了！a breeze 是很道地的說法。"},
                {"text": "B. The road had zero wind today.", "correct": False, "feedback": "直譯 breeze 會變成沒風，意思錯誤。"},
                {"text": "C. My car moved with maximum happiness.", "correct": False, "feedback": "不符合母語人士表達習慣。"},
            ],
        },
    },
    {
        "id": "food-dining",
        "title": "05 · 美食與午餐",
        "badge": 3,
        "sentences": [
            {"id": "s13", "tone": "casual", "toneLabel": "輕鬆自然", "en": "Any good lunch spots around here you’d recommend?", "zh": "這附近有什麼推薦的好吃午餐店嗎？", "context": "新同事或外地訪客超好用的破冰句。"},
            {"id": "s14", "tone": "warm", "toneLabel": "溫暖親切", "en": "I’m craving something light and fresh today.", "zh": "我今天特別想吃清爽一點的食物。", "context": "crave 表示很想吃某樣東西。"},
            {"id": "s15", "tone": "pro", "toneLabel": "得體專業", "en": "That new place down the street is definitely worth a try.", "zh": "街口那家新開的店真的很值得一試。", "context": "適合推薦餐廳給主管或客戶。"},
        ],
        "vocab": [
            {"word": "crave", "pos": "verb", "meaning": "渴望、很想吃", "example": "I’m really craving ramen tonight."},
            {"word": "spot", "pos": "noun", "meaning": "地點、店家（口語）", "example": "This is my favorite lunch spot."},
            {"word": "worth a try", "pos": "phrase", "meaning": "值得一試", "example": "Their iced latte is definitely worth a try."},
        ],
        "quiz": {
            "id": "q5",
            "prompt": "中午很想吃清爽的食物，哪一句最自然？",
            "options": [
                {"text": "A. My stomach orders zero heavy grease.", "correct": False, "feedback": "太像翻譯機。"},
                {"text": "B. I’m craving something light and fresh today.", "correct": True, "feedback": "答對了！crave + light and fresh 最道地。"},
                {"text": "C. I desire weightless food items.", "correct": False, "feedback": "weightless 是物理上的無重量，不是清爽。"},
            ],
        },
    },
    {
        "id": "meetings-work",
        "title": "06 · 會議開場暖身",
        "badge": 3,
        "sentences": [
            {"id": "s16", "tone": "casual", "toneLabel": "輕鬆自然", "en": "How’s your week shaping up so far?", "zh": "你這週到目前為止過得怎麼樣？", "context": "shape up 指事情進展如何。"},
            {"id": "s17", "tone": "warm", "toneLabel": "溫暖親切", "en": "Hope you’re having a smooth start to the week.", "zh": "希望你這週開局一切順利。", "context": "週一線上會議開場超加分。"},
            {"id": "s18", "tone": "pro", "toneLabel": "得體專業", "en": "We’ll give everyone a couple of minutes to trickle in.", "zh": "我們再等幾分鐘讓大家陸續上線。", "context": "trickle in 形容人們三三兩兩陸續進場。"},
        ],
        "vocab": [
            {"word": "shape up", "pos": "phrasal verb", "meaning": "進展、成形", "example": "The project is shaping up nicely."},
            {"word": "trickle in", "pos": "phrasal verb", "meaning": "陸續進場／上線", "example": "People are starting to trickle in for the meeting."},
            {"word": "smooth", "pos": "adjective", "meaning": "順利的、平順的", "example": "It’s been a pretty smooth week so far."},
        ],
        "quiz": {
            "id": "q6",
            "prompt": "線上會議時間剛到、還有幾位同事沒上線，你想說「我們再等幾分鐘讓大家陸續進來」，怎麼說最專業？",
            "options": [
                {"text": "A. We’ll give everyone a couple of minutes to trickle in.", "correct": True, "feedback": "答對了！trickle in 是非常道地的商務用語。"},
                {"text": "B. Let us pause for late humans to appear.", "correct": False, "feedback": "語氣不禮貌且生硬。"},
                {"text": "C. Everyone must drop into the screen slowly.", "correct": False, "feedback": "不符合英文慣用法。"},
            ],
        },
    },
    {
        "id": "sports-hobbies",
        "title": "07 · 運動與興趣",
        "badge": 3,
        "sentences": [
            {"id": "s19", "tone": "casual", "toneLabel": "輕鬆自然", "en": "Have you been getting out for any workouts lately?", "zh": "你最近有出去運動一下嗎？", "context": "聊天開啟健身、跑步或球類話題。"},
            {"id": "s20", "tone": "warm", "toneLabel": "溫暖親切", "en": "It’s a great way to clear your head after a long day.", "zh": "忙碌一整天後，這真的很能讓人放鬆放空。", "context": "clear your head 指釐清思緒、釋放壓力。"},
            {"id": "s21", "tone": "pro", "toneLabel": "得體專業", "en": "Did you catch the race over the weekend?", "zh": "你週末有看比賽／賽事嗎？", "context": "catch 在口語裡常指「看到、趕上（轉播）」。"},
        ],
        "vocab": [
            {"word": "clear your head", "pos": "phrase", "meaning": "放空、釐清思緒", "example": "A quick jog helps me clear my head."},
            {"word": "catch", "pos": "verb", "meaning": "觀看、趕上（節目或賽事）", "example": "Did you catch the highlights last night?"},
            {"word": "workout", "pos": "noun", "meaning": "運動、健身訓練", "example": "I squeezed in a short workout before dinner."},
        ],
        "quiz": {
            "id": "q7",
            "prompt": "想表達「下班去游泳或運動一下，真的很舒壓、能放空」，哪一句最自然？",
            "options": [
                {"text": "A. It empties my skull completely.", "correct": False, "feedback": "直譯太怪異。"},
                {"text": "B. It’s a great way to clear your head.", "correct": True, "feedback": "答對了！clear your head 最自然道地。"},
                {"text": "C. It washes my brain after work.", "correct": False, "feedback": "brainwash 是洗腦，意思完全不同。"},
            ],
        },
    },
]


def build_payload(date_str: str) -> dict:
    seed = int(date_str.replace("-", ""))
    rng = random.Random(seed)

    modules = []
    for mod in BASE_MODULES:
        copied = json.loads(json.dumps(mod, ensure_ascii=False))
        sentences = copied.get("sentences", [])
        if len(sentences) > 1:
            shift = seed % len(sentences)
            copied["sentences"] = sentences[shift:] + sentences[:shift]
        vocab = copied.get("vocab", [])
        if len(vocab) > 1:
            rng.shuffle(vocab)
            copied["vocab"] = vocab
        modules.append(copied)

    shift_mod = seed % len(modules)
    modules = modules[shift_mod:] + modules[:shift_mod]

    return {
        "date": date_str,
        "source": "scheduled-rotation",
        "title": "每日英文 Small Talk 練習（每日自動更新版）",
        "subtitle": "固定網址自動讀取 data/latest.json · 每日輪替免金鑰",
        "modules": modules,
    }


def main() -> None:
    tz_name = os.environ.get("TZ", "Asia/Taipei")
    today_str = datetime.datetime.now(ZoneInfo(tz_name)).strftime("%Y-%m-%d")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = build_payload(today_str)

    latest_path = DATA_DIR / "latest.json"
    dated_path = DATA_DIR / f"{today_str}.json"

    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    latest_path.write_text(text, encoding="utf-8")
    dated_path.write_text(text, encoding="utf-8")
    print(f"Wrote {latest_path} and {dated_path} with {len(payload['modules'])} modules.")


if __name__ == "__main__":
    main()