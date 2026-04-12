"""Lazada 抓取器"""

from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper
from ..core.browser_scraper import BrowserScraper


class LazadaScraper(BaseScraper):
    """Lazada 商品数据抓取 — 支持多站点"""

    DEFAULT_METHOD = "browser"

    SITES = {
        "sg": "https://www.lazada.sg",
        "my": "https://www.lazada.com.my",
        "th": "https://www.lazada.co.th",
        "vn": "https://www.lazada.vn",
        "ph": "https://www.lazada.com.ph",
        "id": "https://www.lazada.co.id",
    }

    def __init__(self, proxy_manager=None, site="sg"):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)
        self.browser = BrowserScraper(proxy_manager)
        self.site = site
        self.base_url = self.SITES.get(site, self.SITES["sg"])

    def search(self, query: str, **kwargs) -> list[dict]:
        url = f"{self.base_url}/catalog/?q={query}"
        return self.browser.fetch_multiple_sync(
            url,
            item_selector="[data-qa-locator='product-item'], .Bm3ON",
            fields={
                "title": ".RfADt a, .Title--TextWrapper",
                "price": ".ooOxS, .price--OJ7AX",
                "rating": ".ratig-num, .Rating--RatingWrapper",
                "sold": "._1cEkb, .sale-qty",
            },
            scroll_times=4,
        )

    def product(self, url: str) -> dict:
        from bs4 import BeautifulSoup
        html = self.browser.fetch_sync(url)
        if not html:
            return {}
        soup = BeautifulSoup(html, "lxml")
        title = soup.select_one("h1, .pdp-mod-product-badge-title")
        price = soup.select_one(".pdp-price, .product-price")
        return {
            "title": title.get_text(strip=True) if title else None,
            "price": price.get_text(strip=True) if price else None,
            "url": url,
            "platform": "lazada",
        }
