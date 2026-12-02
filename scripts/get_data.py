from pathlib import Path
import httpx

HEADERS = {"User-Agent": "Mozilla/5.0"}  # the ITF site can reject plain Python requests

MATCH_BASE = "https://raw.githubusercontent.com/Aneeshers/tennis-sackmann-archive/main/atp"
PDFS = {
    "2026-rules-of-tennis-english.pdf":
        "https://www.itftennis.com/media/7221/2026-rules-of-tennis-english.pdf",
    "2026-amendments-to-the-rules-of-tennis-and-beach-tennis.pdf":
        "https://www.itftennis.com/media/7224/2026-amendments-to-the-rules-of-tennis-and-beach-tennis.pdf",
}

Path("data").mkdir(exist_ok=True)
Path("docs").mkdir(exist_ok=True)


def download(url: str, dest: Path) -> None:
    if dest.exists():
        print("skip", dest.name)
        return
    r = httpx.get(url, headers=HEADERS, follow_redirects=True, timeout=60)
    if r.status_code == 200:
        dest.write_bytes(r.content)
        print("ok  ", dest.name)
    else:
        print("FAIL", dest.name, r.status_code)


for year in range(2000, 2025):
    name = f"atp_matches_{year}.csv"
    download(f"{MATCH_BASE}/{name}", Path("data") / name)

for name, url in PDFS.items():
    download(url, Path("docs")/name)