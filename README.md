<h1 align="center">📖 Daily Quran Bot</h1>

<p align="center">
  بوت على منصة X ينشر صفحتين من المصحف الشريف يومياً، ويختم القرآن كاملاً كل 302 يوم
  <br>
  An X (Twitter) bot that posts two pages of the Holy Quran every day, completing a full reading every 302 days.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/GitHub_Actions-Scheduled-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="GitHub Actions">
  <img src="https://img.shields.io/badge/X_API-Tweepy-000000?style=flat-square&logo=x&logoColor=white" alt="X API">
  <img src="https://img.shields.io/badge/DigitalOcean-Spaces-0080FF?style=flat-square&logo=digitalocean&logoColor=white" alt="DigitalOcean Spaces">
</p>

> **Status:** The bot account is no longer active, but the code is complete and ready to deploy. Add your own X credentials and page images (see [Setup](#-setup)) and it will start posting.

---

## ✨ How it works

Once deployed, a GitHub Actions workflow runs the bot every day at **02:00 (Riyadh time)**. The bot:

1. **Works out today's pages** from the number of days since `START_DATE`, two pages per day. No database or saved state is needed.
2. **Downloads the two page images** from cloud storage (DigitalOcean Spaces CDN).
3. **Compresses** any image above X's ~5 MB limit by converting it to JPEG.
4. **Posts a tweet** with both pages side by side in the correct mushaf order (right page on the right), with a caption showing the page numbers and the Juz:

   ```
   الصفحة رقم 1 و 2 — الجزء 1
   #القرآن_الكريم #تدبر
   ```

After page 604 it starts again from the beginning automatically.

## 🗂️ Project structure

```
├── Quran.py                  # The bot: calculates pages, uploads images, posts the tweet
├── convert_to_images.py      # One-time script: converts the mushaf PDF into page images
├── requirements.txt
└── .github/workflows/
    └── main.yml              # Daily schedule (cron) + manual run
```

## 🚀 Setup

### 1. Prepare the page images

Convert the mushaf PDF into one PNG per page (requires [Poppler](https://poppler.freedesktop.org/) for `pdf2image`):

```bash
pip install -r requirements.txt
python convert_to_images.py   # reads Quran.pdf → pages/page_001.png, page_002.png, ...
```

Upload the `pages/` folder to any public storage (the bot uses DigitalOcean Spaces). The bot expects the files at:

```
<PAGES_BASE_URL>/page_004.png ... page_607.png
```

> The first 3 images are the PDF's cover pages, so Quran page 1 is `page_004.png`. Adjust `START_PAGE` / `END_PAGE` in `Quran.py` if your PDF differs.

### 2. Get X API credentials

Create an app in the [X Developer Portal](https://developer.x.com/) with **Read and Write** permissions, and generate the API key/secret and access token/secret for the bot account.

### 3. Add GitHub Secrets

In the repo, go to **Settings → Secrets and variables → Actions** and add:

| Secret | Description |
|---|---|
| `X_API_KEY` | X API key |
| `X_API_SECRET` | X API secret |
| `X_ACCESS_TOKEN` | Bot account access token |
| `X_ACCESS_SECRET` | Bot account access token secret |
| `PAGES_BASE_URL` | Base URL of the page images |
| `START_DATE` | Day the bot posts page 1, e.g. `2025-10-07` |
| `TIMEZONE` | e.g. `Asia/Riyadh` |

The workflow then runs daily on its own. If GitHub has disabled the scheduled workflow after a long period of inactivity, re-enable it from the **Actions** tab. To run it now, open the **Actions** tab, choose **📖 Daily Quran Bot** and click **Run workflow**.

## 🧪 Running locally

Create a `.env` file with the same variables as above (never commit it), then:

```bash
DRY_RUN=true python Quran.py              # prints today's pages without tweeting
DRY_RUN=true DAYS_SHIFT=1 python Quran.py # simulates tomorrow
```

| Variable | Purpose |
|---|---|
| `DRY_RUN` | `true` = print the result without posting |
| `DAYS_SHIFT` | Shift the date by N days for testing |

## 🛠️ Built with

- **Python 3.11**: `tweepy`, `requests`, `Pillow`, `python-dotenv`, `pdf2image`
- **X API**: v1.1 for media upload, v2 for posting
- **GitHub Actions**: scheduled daily run
- **DigitalOcean Spaces**: image hosting and CDN
