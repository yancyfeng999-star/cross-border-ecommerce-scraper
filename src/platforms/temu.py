"""Temu 抓取器"""

from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper
from ..core.browser_scraper import BrowserScraper


class TemuScraper(BaseScraper):
    """Temu 商品数据抓取"""

    BASE_URL = "https://www.temu.com"
    DEFAULT_METHOD = "browser"

    def __init__(self, proxy_manager=None):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)
        self.browser = BrowserScraper(proxy_manager)

    def search(self, query: str, **kwargs) -> list[dict]:
        url = f"{self.base_url}/search_result.html?search_key={query}"
        return self.browser.fetch_multiple_sync(
            url,
            item_selector="[class*='product-card'], [class*='_2L_OG']",
            fields={
                "title": "[class*='title'], [class*='_2L_OG'] span",
                "price": "[class*='price'], [class*='_2de0t']",
                "sold": "[class*='sold'], [class*='sale']",
                "rating": "[class*='rating'], [class*='star']",
            },
            scroll_times=5,
        )

    def product(self, url: str) -> dict:
        from bs4 import BeautifulSoup
        html = self.browser.fetch_sync(url)
        if not html:
            return {}
        soup = BeautifulSoup(html, "lxml")
        title = soup.select_one("h1, [class*='product-title']")
        price = soup.select_one("[class*='price'], [class*='sale-price']")
        return {
            "title": title.get_text(strip=True) if title else None,
            "price": price.get_text(strip=True) if price else None,
            "url": url,
            "platform": "temu",
        }
