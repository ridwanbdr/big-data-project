import requests
from bs4 import BeautifulSoup
import random
from datetime import datetime

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:118.0) Gecko/20100101 Firefox/118.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5_2) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15",
    "Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Mobile Safari/537.36",
]

def get_random_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "en-US,en;q=0.9,id;q=0.8",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Connection": "keep-alive",
    }

def crawl_kompas(target_date: str = None):
    """
    Scrape artikel dari bola.kompas.com dan return sebagai list of dicts.
    
    Args:
        target_date: Format YYYY-MM-DD, default=today
        
    Returns:
        list: List of article dictionaries
    """
    if not target_date:
        target_date = datetime.today().strftime("%Y-%m-%d")

    url = f"https://bola.kompas.com/search/{target_date}/1"
    print(f"[KOMPAS] Scraping: {url}")

    max_retries = 3
    response = None
    
    for attempt in range(max_retries):
        try:
            headers = get_random_headers()
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            print(f"[KOMPAS] ✅ Berhasil fetch halaman (attempt {attempt+1})")
            break
        except requests.RequestException as e:
            print(f"[KOMPAS] ⚠️ Gagal fetch, percobaan {attempt+1}/{max_retries}: {e}")
            if attempt == max_retries - 1:
                print("[KOMPAS] ❌ Gagal total setelah retry. Return empty list.")
                return []

    soup = BeautifulSoup(response.text, "html.parser")

    # Selector CSS untuk artikel
    articles = soup.select(
        "body.theme--bola div.wrap div.container.clearfix "
        "div.row.mt3.col-offset-fluid.clearfix div.col-bs10-7 "
        "div.latest--news.mt2.clearfix div.article__list.clearfix"
    )

    if not articles:
        print("[KOMPAS] ⚠️ Tidak ada artikel ditemukan dengan selector.")
        return []

    all_data = []
    for idx, art in enumerate(articles, 1):
        try:
            link_tag = art.find("a", class_="article__link")
            judul = link_tag.get_text(strip=True) if link_tag else None
            link = link_tag["href"] if link_tag and link_tag.has_attr("href") else None

            tanggal_tag = art.find("div", class_="article__date")
            tanggal = tanggal_tag.get_text(strip=True) if tanggal_tag else None

            subtitle_tag = art.find("div", class_="article__subtitle")
            subtitle = subtitle_tag.get_text(strip=True) if subtitle_tag else None

            img_tag = art.find("img")
            foto = None
            if img_tag:
                if img_tag.has_attr("data-src"):
                    foto = img_tag["data-src"]
                elif img_tag.has_attr("src"):
                    foto = img_tag["src"]

            if judul or link:
                all_data.append({
                    "src": "kompas",
                    "fmt": "html",
                    "ts": datetime.utcnow().isoformat(),
                    "text": judul,
                    "kv": {
                        "url": link,
                        "date": tanggal,
                        "tags": subtitle,
                        "photo": foto
                    }
                })
        except Exception as e:
            print(f"[KOMPAS] ⚠️ Error parsing artikel #{idx}: {e}")
            continue

    print(f"[KOMPAS] ✅ Berhasil scrape {len(all_data)} artikel")
    return all_data


# Test function (akan di-comment saat production)
if __name__ == "__main__":
    result = crawl_kompas()
    print(f"\n=== TEST RESULT ===")
    print(f"Total artikel: {len(result)}")
    if result:
        print(f"Sample artikel pertama: {result[0]}")