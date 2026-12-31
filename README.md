# Small Talk Hub · 每日自動排程完整包

已將前端 `index.html` 與 GitHub Actions 排程串接完成：
- `index.html`：啟動時自動 `fetch('./data/latest.json?v=' + Date.now())` 動態渲染主題、句型、單字卡與測驗（保留雙層語音、搜尋/語氣篩選、收藏與 KPI）。
- `.github/workflows/daily-small-talk.yml`：每天台灣時間 07:00（UTC `23:00`）自動執行，也支援手動 `Run workflow`。
- `scripts/generate_daily.py`：更新 `data/YYYY-MM-DD.json` 與 `data/latest.json`。
