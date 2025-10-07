import os
import datetime
import requests
import tempfile
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
import tweepy
from PIL import Image

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()

# --- Twitter/X credentials (BOT account) ---
API_KEY = os.getenv("X_API_KEY")
API_SECRET = os.getenv("X_API_SECRET")
ACCESS_TOKEN = os.getenv("X_ACCESS_TOKEN")
ACCESS_SECRET = os.getenv("X_ACCESS_SECRET")

# --- Base URL of the Quran images ---
# Example: https://quran-pages-fsb.sfo3.cdn.digitaloceanspaces.com
PAGES_BASE_URL = os.getenv("PAGES_BASE_URL", "").rstrip("/")

# --- Configuration ---
# START_DATE = the first day your bot should begin posting pages
START_DATE = datetime.date.fromisoformat(os.getenv("START_DATE", "2025-10-07"))
TZ = ZoneInfo(os.getenv("TIMEZONE", "Asia/Riyadh"))

# Testing helpers:
#  - DAYS_SHIFT: use +1 to simulate "tomorrow" (or any integer +/-)
#  - DRY_RUN: set to "true" to print what would happen without tweeting
DAYS_SHIFT = int(os.getenv("DAYS_SHIFT", "0"))
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"

# --- Mushaf pages range (actual content to show) ---
START_PAGE = 4
END_PAGE = 607
TOTAL_PAGES = END_PAGE - START_PAGE + 1  # 604 real Quran pages

# -----------------------------
# Tweepy clients
# -----------------------------
client = tweepy.Client(
    consumer_key=API_KEY,
    consumer_secret=API_SECRET,
    access_token=ACCESS_TOKEN,
    access_token_secret=ACCESS_SECRET,
)

auth = tweepy.OAuth1UserHandler(API_KEY, API_SECRET, ACCESS_TOKEN, ACCESS_SECRET)
api_v1 = tweepy.API(auth)

# -----------------------------
# Juz (part) mapping
# -----------------------------
JUZ_PAGE_RANGES = [
    (1, 21), (22, 42), (43, 62), (63, 82), (83, 101),
    (102, 121), (122, 141), (142, 161), (162, 181), (182, 201),
    (202, 221), (222, 241), (242, 261), (262, 281), (282, 301),
    (302, 321), (322, 341), (342, 361), (362, 381), (382, 401),
    (402, 421), (422, 441), (442, 461), (462, 481), (482, 501),
    (502, 521), (522, 541), (542, 561), (562, 581), (582, 604)
]

def get_juz_number(real_page: int) -> int:
    """Return the Juz number (1..30) based on the actual Quran page number."""
    for i, (lo, hi) in enumerate(JUZ_PAGE_RANGES, start=1):
        if lo <= real_page <= hi:
            return i
    return 30

def day_pages() -> tuple[int, int]:
    """
    Return today's RIGHT and LEFT page numbers (file indices) based on date.
    - RIGHT page = p1, LEFT page = p2.
    - Stateless: computed from days since START_DATE.
    - Apply DAYS_SHIFT AFTER clamping negative days to zero.
    """
    today = datetime.datetime.now(TZ).date()
    days = (today - START_DATE).days
    if days < 0:
        days = 0
    days += DAYS_SHIFT  # apply testing shift AFTER clamping

    offset = (2 * days) % TOTAL_PAGES
    p1 = START_PAGE + offset  # right page
    p2 = p1 + 1 if p1 < END_PAGE else START_PAGE  # left page
    return p1, p2

def page_url(n: int) -> str:
    """Return full image URL for page number n."""
    return f"{PAGES_BASE_URL}/page_{n:03d}.png"

def fetch_tmp(url: str) -> str:
    """Download the image into a temporary file and return its path."""
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
    tmp.write(r.content)
    tmp.close()
    return tmp.name

def shrink_if_needed(path: str, max_bytes: int = 4_900_000) -> str:
    """
    Convert to JPEG if file is too large (> ~5MB) to reduce upload errors.
    Returns the same path or a new JPEG path if smaller.
    """
    try:
        if os.path.getsize(path) <= max_bytes:
            return path
        out = path.rsplit(".", 1)[0] + ".jpg"
        with Image.open(path).convert("RGB") as im:
            im.save(out, "JPEG", quality=92, optimize=True)
        return out if os.path.getsize(out) < os.path.getsize(path) else path
    except Exception:
        return path

def upload_media_smart(path: str):
    """
    Upload media via v1.1 API.
    If the file is large, use chunked upload automatically.
    """
    size = os.path.getsize(path)
    if size <= 4_900_000:
        return api_v1.media_upload(filename=path, media_category="tweet_image")
    return api_v1.media_upload(filename=path, media_category="tweet_image", chunked=True)

def main():
    # Compute today's pages
    p1, p2 = day_pages()            # p1 = right, p2 = left
    real1 = p1 - START_PAGE + 1     # real page numbers 1..604
    real2 = p2 - START_PAGE + 1
    juz = get_juz_number(real1)

    # Download images
    right_tmp = fetch_tmp(page_url(p1))
    left_tmp  = fetch_tmp(page_url(p2))

    # Optionally shrink large images
    right_tmp = shrink_if_needed(right_tmp)
    left_tmp  = shrink_if_needed(left_tmp)

    # Dry-run mode: print what would happen, then exit
    if DRY_RUN:
        print("=== DRY RUN MODE ===")
        print(f"Would post pages: RIGHT={p1} (real {real1}), LEFT={p2} (real {real2})")
        print(f"Juz: {juz}")
        print(f"URLs:\n  {page_url(p2)}\n  {page_url(p1)}")
        return

    # Upload LEFT first, then RIGHT (Twitter displays images left-to-right)
    m_left  = upload_media_smart(left_tmp)   # appears on the LEFT
    m_right = upload_media_smart(right_tmp)  # appears on the RIGHT

    # Build tweet text (Arabic)
    text = f"الصفحة رقم {real1} و {real2} — الجزء {juz}\n#القرآن_الكريم #تدبر"

    # Post the tweet (v2)
    resp = client.create_tweet(text=text, media_ids=[m_left.media_id_string, m_right.media_id_string])
    tweet_id = resp.data["id"]

    print(f"✅ Tweet posted | id={tweet_id} | right={p1}, left={p2} | real pages {real1}&{real2} | Juz {juz}")

if __name__ == "__main__":
    main()
