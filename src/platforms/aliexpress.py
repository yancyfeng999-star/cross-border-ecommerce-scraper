"""AliExpress 抓取器"""

from bs4 import BeautifulSoup
from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper
from ..core.browser_scraper import BrowserScraper


class AliExpressScraper(BaseScraper):
    """AliExpress 商品数据抓取"""

    BASE_URL = "https://www.aliexpress.com"
    DEFAULT_METHOD = "browser"

    def __init__(self, proxy_manager=None):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)
        self.browser = BrowserScraper(proxy_manager)

    def search(self, query: str, **kwargs) -> list[dict]:
        page = kwargs.get("page", 1)
        sort_by = kwargs.get("sort_by", "default")

        url = f"{self.base_url}/w/wholesale-{query}.html"
        if page > 1:
            url += f"?page={page}"

        return self.browser.fetch_multiple_sync(
            url,
            item_selector="[class*='search-card-item'], [class*='manhattan--container']",
            fields={
                "title": "[class*='title'], [class*='item-title-text']",
                "price": "[class*='price'], [class*='item-price']",
                "rating": "[class*='rating'], [class*='evaluation']",
                "orders": "[class*='trade'], [class*='sold']",
            },
            scroll_times=5,
        )

    def product(self, url: str) -> dict:
        if not url.startswith("http"):
            url = f"{self.base_url}/item/{url}.html"

        html = self.browser.fetch_sync(url)
        if not html:
            return {}
        soup = BeautifulSoup(html, "lxml")
        title = soup.select_one("h1, [class*='product-title']")
        price = soup.select_one("[class*='product-price'], [class*='uniform-banner']")
        return {
            "title": title.get_text(strip=True) if title else None,
            "price": price.get_text(strip=True) if price else None,
            "url": url,
            "platform": "aliexpress",
        }
