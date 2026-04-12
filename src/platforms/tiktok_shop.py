"""TikTok Shop 抓取器"""

from bs4 import BeautifulSoup
from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper
from ..core.browser_scraper import BrowserScraper


class TikTokShopScraper(BaseScraper):
    """TikTok Shop 商品数据抓取"""

    BASE_URL = "https://shop.tiktok.com"
    DEFAULT_METHOD = "browser"

    def __init__(self, proxy_manager=None):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)
        self.browser = BrowserScraper(proxy_manager)

    def search(self, query: str, **kwargs) -> list[dict]:
        url = f"{self.base_url}/search?keyword={query}"
        return self.browser.fetch_multiple_sync(
            url,
            item_selector="[class*='product-card'], [class*='search-result-item']",
            fields={
                "title": "[class*='title'], [class*='name']",
                "price": "[class*='price']",
                "sales": "[class*='sold'], [class*='sales']",
                "rating": "[class*='rating'], [class*='star']",
            },
            scroll_times=5,
        )

    def product(self, url: str) -> dict:
        html = self.browser.fetch_sync(url)
        if not html:
            return {}
        soup = BeautifulSoup(html, "lxml")
        title = soup.select_one("[class*='product-title'], h1")
        price = soup.select_one("[class*='price'], [class*='sale-price']")
        return {
            "title": title.get_text(strip=True) if title else None,
            "price": price.get_text(strip=True) if price else None,
            "url": url,
            "platform": "tiktok_shop",
        }
