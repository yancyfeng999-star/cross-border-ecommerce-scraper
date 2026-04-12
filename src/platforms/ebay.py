"""eBay 抓取器"""

from bs4 import BeautifulSoup
from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper


class EbayScraper(BaseScraper):
    """eBay 商品数据抓取 — 支持多站点"""

    DEFAULT_METHOD = "http"

    SITES = {
        "com": "https://www.ebay.com",
        "co.uk": "https://www.ebay.co.uk",
        "de": "https://www.ebay.de",
        "au": "https://www.ebay.com.au",
    }

    def __init__(self, proxy_manager=None, site="com"):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)
        self.site = site
        self.base_url = self.SITES.get(site, self.SITES["com"])

    def search(self, query: str, **kwargs) -> list[dict]:
        page = kwargs.get("page", 1)
        sort_by = kwargs.get("sort_by", "12")  # 12=Best Match

        url = f"{self.base_url}/sch/i.html"
        params = {
            "_nkw": query,
            "_pgn": page,
            "_sop": sort_by,
        }

        resp = self.http.get(url, params=params, headers=self.get_headers())
        if not resp or resp.status_code != 200:
            return []

        return self._parse_search_results(resp.text)

    def product(self, url: str) -> dict:
        if not url.startswith("http"):
            url = f"{self.base_url}/itm/{url}"

        resp = self.http.get(url, headers=self.get_headers())
        if not resp or resp.status_code != 200:
            return {}

        return self._parse_product(resp.text, url)

    def _parse_search_results(self, html: str) -> list[dict]:
        soup = BeautifulSoup(html, "lxml")
        results = []

        for item in soup.select(".s-item"):
            try:
                title_elem = item.select_one(".s-item__title")
                price_elem = item.select_one(".s-item__price")
                link_elem = item.select_one(".s-item__link")
                shipping_elem = item.select_one(".s-item__shipping")
                condition_elem = item.select_one(".SECONDARY_INFO")

                title = title_elem.get_text(strip=True) if title_elem else None
                if not title or title == "Shop on eBay":
                    continue

                results.append({
                    "title": title,
                    "price": price_elem.get_text(strip=True) if price_elem else None,
                    "shipping": shipping_elem.get_text(strip=True) if shipping_elem else None,
                    "condition": condition_elem.get_text(strip=True) if condition_elem else None,
                    "url": link_elem.get("href") if link_elem else None,
                })
            except Exception:
                continue

        return results

    def _parse_product(self, html: str, url: str) -> dict:
        soup = BeautifulSoup(html, "lxml")

        title = soup.select_one("h1.x-item-title__mainTitle span")
        price = soup.select_one(".x-price-primary span")
        condition = soup.select_one(".x-item-condition-text span")
        description_iframe = soup.select_one("#desc_ifr")

        return {
            "title": title.get_text(strip=True) if title else None,
            "price": price.get_text(strip=True) if price else None,
            "condition": condition.get_text(strip=True) if condition else None,
            "description_url": description_iframe.get("src") if description_iframe else None,
            "url": url,
            "platform": "ebay",
        }
