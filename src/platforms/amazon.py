"""Amazon 抓取器"""

from bs4 import BeautifulSoup
from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper


class AmazonScraper(BaseScraper):
    """Amazon 商品数据抓取"""

    BASE_URL = "https://www.amazon.com"
    DEFAULT_METHOD = "http"

    def __init__(self, proxy_manager=None, site="com"):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)
        self.site = site
        self.base_url = f"https://www.amazon.{site}" if site != "com" else self.BASE_URL

    def search(self, query: str, **kwargs) -> list[dict]:
        page = kwargs.get("page", 1)
        sort_by = kwargs.get("sort_by", "relevanceblender")

        url = f"{self.base_url}/s"
        params = {"k": query, "page": page, "s": sort_by}

        resp = self.http.get(url, params=params, headers=self.get_headers())
        if not resp or resp.status_code != 200:
            print(f"Amazon 搜索失败: HTTP {resp.status_code if resp else 'No response'}")
            return []

        return self._parse_search_results(resp.text)

    def product(self, url: str) -> dict:
        if not url.startswith("http"):
            url = f"{self.base_url}/dp/{url}"

        resp = self.http.get(url, headers=self.get_headers())
        if not resp or resp.status_code != 200:
            return {}

        return self._parse_product(resp.text, url)

    def _parse_search_results(self, html: str) -> list[dict]:
        soup = BeautifulSoup(html, "lxml")
        results = []

        for item in soup.select('[data-component-type="s-search-result"]'):
            try:
                title_elem = item.select_one("h2 a span")
                price_whole = item.select_one(".a-price-whole")
                price_frac = item.select_one(".a-price-fraction")
                rating_elem = item.select_one(".a-icon-star-small .a-icon-alt")
                link_elem = item.select_one("h2 a")
                asin = item.get("data-asin", "")

                price = None
                if price_whole:
                    pw = price_whole.get_text(strip=True).replace(".", "")
                    pf = price_frac.get_text(strip=True) if price_frac else "00"
                    price = f"${pw}.{pf}"

                url = ""
                if link_elem:
                    href = link_elem.get("href", "")
                    url = f"{self.base_url}{href}" if href.startswith("/") else href

                results.append({
                    "title": title_elem.get_text(strip=True) if title_elem else None,
                    "price": price,
                    "rating": rating_elem.get_text(strip=True) if rating_elem else None,
                    "asin": asin,
                    "url": url,
                })
            except Exception:
                continue

        return results

    def _parse_product(self, html: str, url: str) -> dict:
        soup = BeautifulSoup(html, "lxml")

        title = soup.select_one("#productTitle")
        price = soup.select_one(".a-price .a-offscreen")
        rating = soup.select_one("#acrPopover .a-icon-alt")
        description = soup.select_one("#feature-bullets")
        availability = soup.select_one("#availability span")

        return {
            "title": title.get_text(strip=True) if title else None,
            "price": price.get_text(strip=True) if price else None,
            "rating": rating.get_text(strip=True) if rating else None,
            "description": description.get_text(strip=True) if description else None,
            "availability": availability.get_text(strip=True) if availability else None,
            "url": url,
            "platform": "amazon",
        }
