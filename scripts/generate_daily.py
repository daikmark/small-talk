#!/usr/bin/env python3

import datetime

import json

import os

import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d")

def sanitize_quotes(obj):

    if isinstance(obj, str):

        return obj.replace("'", "’")

    if isinstance(obj, list):

        return [sanitize_quotes(x) for x in obj]

    if isinstance(obj, dict):

        return {k: sanitize_quotes(v) for k, v in obj.items()}

    return obj

def load_seed_modules():

    latest_path = os.path.join(DATA_DIR, "latest.json")

    if os.path.exists(latest_path):

        with open(latest_path, "r", encoding="utf-8") as f:

            data = json.load(f)

            if isinstance(data.get("modules"), list) and data["modules"]:

                return data["modules"]

    return []

def fetch_from_gemini(api_key):

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

    prompt = (

        f"Today is {TODAY}. Generate 3 daily English Small Talk modules in JSON array format "

        "with Traditional Chinese explanations and US English sentences. "

        "Schema: [{\"id\":\"m1\",\"title\":\"01 · 主題\",\"badge\":3,"

        "\"sentences\":[{\"id\":\"s1\",\"tone\":\"casual|warm|pro\",\"toneLabel\":\"輕鬆自然|溫暖親切|得體專業\",\"en\":\"...\",\"zh\":\"...\",\"context\":\"...\"}],"

        "\"vocab\":[{\"word\":\"...\",\"pos\":\"...\",\"meaning\":\"...\",\"example\":\"...\"}],"

        "\"quiz\":{\"id\":\"q1\",\"prompt\":\"...\",\"options\":[{\"text\":\"A. ...\",\"correct\":false,\"feedback\":\"...\"},{\"text\":\"B. ...\",\"correct\":true,\"feedback\":\"...\"},{\"text\":\"C. ...\",\"correct\":false,\"feedback\":\"...\"}]}}]. "

        "Use curly apostrophe ’ in English strings. Output ONLY JSON array."

    )

    payload = {

        "contents": [{"parts": [{"text": prompt}]}],

        "generationConfig": {"responseMimeType": "application/json"}

    }

    req = urllib.request.Request(

        url,

        data=json.dumps(payload).encode("utf-8"),

        headers={"Content-Type": "application/json"},

        method="POST"

    )

    with urllib.request.urlopen(req, timeout=30) as resp:

        data = json.loads(resp.read().decode("utf-8"))

        text = data["candidates"][0]["content"]["parts"][0]["text"]

        parsed = json.loads(text)

        if isinstance(parsed, list) and parsed:

            return parsed

    return None

def main():

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    modules = None

    source = "fallback"

    if api_key:

        try:

            modules = fetch_from_gemini(api_key)

            if modules:

                source = "gemini-api"

        except Exception as exc:

            print(f"Gemini API fallback: {exc}")

    if not modules:

        modules = load_seed_modules()

    payload = {

        "date": TODAY,

        "source": source,

        "title": "每日英文 Small Talk 練習（每日自動更新版）",

        "subtitle": "固定網址自動讀取 data/latest.json · 支援 Web Speech API、雲端 TTS 備援。",

        "modules": sanitize_quotes(modules)

    }

    for target in (

        os.path.join(DATA_DIR, f"{TODAY}.json"),

        os.path.join(DATA_DIR, "latest.json")

    ):

        with open(target, "w", encoding="utf-8") as f:

            json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"Updated data/latest.json for {TODAY} ({source})")

if __name__ == "__main__":

    main()
 
