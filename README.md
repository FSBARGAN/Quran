# 📖 Quran Daily Bot

A simple Python bot that automatically posts **two Quran pages daily** to X (Twitter)  
starting from *page_004.png* up to *page_607.png*, then loops back to the beginning.

---

## 🧠 Features

- ✅ Posts two Quran pages daily in correct Mushaf order (right → left)
- ✅ Automatically calculates today’s pages based on `START_DATE`
- ✅ Supports testing with `DAYS_SHIFT` (simulate future days)
- ✅ Safe handling for large images (auto shrink)
- ✅ Fully automated with GitHub Actions (daily posting)
- ✅ Supports manual local run on macOS

---

## ⚙️ Local Setup (macOS)

### 1️⃣ Clone the repository
```bash
git clone https://github.com/<your-username>/quran-bot.git
cd quran-bot

2️⃣ Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

brew install python

pip install --upgrade pip
pip install tweepy python-dotenv requests Pillow
