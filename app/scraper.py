import requests
from bs4 import BeautifulSoup
import time
import re
import asyncio
import aiohttp
from app.database import SessionLocal
from app.models import Item
from sqlalchemy.exc import IntegrityError
import logging
from app.models import Item, PriceHistory

logger = logging.getLogger(__name__)


async def fetch_page(session, page):
    """Sayfayı async olarak çek"""
    base_url = "https://books.toscrape.com/catalogue/page-{}.html"
    try:
        url = base_url.format(page)
        async with session.get(url, timeout=10) as response:
            return await response.text()
    except Exception as e:
        logger.error(f"Sayfa {page} çekilemedi: {e}")
        return None


async def scrape_concurrent(max_pages=10):
    """Çoklu sayfayı paralel olarak çek - 5-10x hızlı!"""
    start_time = time.time()
    print(f">>> Async Scraper başladı ({max_pages} sayfa)")

    db = SessionLocal()
    collected_count = 0
    batch_size = 20
    
    # Concurrent requests (3 sayfa aynı anda)
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_page(session, page) for page in range(1, max_pages + 1)]
        pages_html = await asyncio.gather(*tasks)
    
    # HTML'i parse et ve DB'ye ekle
    for page_num, html in enumerate(pages_html, 1):
        if not html:
            continue
            
        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select(".product_pod")
        print(f">>> Sayfa {page_num}: {len(cards)} kitap bulundu")
        
        for card in cards:
            try:
                title = card.h3.a["title"]
                source_url = card.h3.a["href"]
                source_url = "https://books.toscrape.com/catalogue/" + source_url

                price_text = card.select_one(".price_color").text
                clean_price = re.sub(r"[^\d.,]", "", price_text)
                clean_price = clean_price.replace(",", ".")
                price = float(clean_price)

                image_url = card.img["src"]
                image_url = image_url.replace("../../", "https://books.toscrape.com/")

                item = Item(
                    title=title,
                    price=price,
                    image_url=image_url,
                    source_url=source_url
                )
                db.add(item)
                db.flush()  # ID almak için önemli
                price_history = PriceHistory(
                    price=price,
                    item_id=item.id    
                )
                db.add(price_history)
                collected_count += 1
                
                if collected_count % batch_size == 0:
                    db.commit()
                    print(f">>> {collected_count} item kaydedildi")
                    
            except IntegrityError:
                db.rollback()
            except Exception as e:
                db.rollback()
                logger.error(f"Item hatası: {e}")
    
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    finally:
        db.close()

    duration = int((time.time() - start_time) * 1000)
    print(f">>> Scraper tamamlandı: {collected_count} yeni item eklendi ({duration}ms)")
    return collected_count


def collect_items(max_pages=10):
    """Sync wrapper - FastAPI endpoint'inden çağrılıyor"""
    try:
        return asyncio.run(scrape_concurrent(max_pages))
    except Exception as e:
        logger.error(f"Scraper hatası: {e}")
        return 0