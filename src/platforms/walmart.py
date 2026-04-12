"""Walmart 抓取器"""

from bs4 import BeautifulSoup
from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper


class WalmartScraper(BaseScraper):
    """Walmart 商品数据抓取"""

    BASE_URL = "https://www.walmart.com"
    DEFAULT_METHOD = "http"

    def __init__(self, proxy_manager=None):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)

    def search(self, query: str, **kwargs) -> list[dict]:
        page = kwargs.get("page", 1)

        # Walmart 提供搜索 API 接口
        api_url = f"{self.base_url}/search/api/search"
        params = {
            "q": query,
            "page": page,
            "cat_id": "",
            "facet": "",
            "sort": "best_seller",
        }

        headers = self.get_headers()
        headers["Accept"] = "application/json"
        headers["Referer"] = f"{self.base_url}/search?q={query}"

        resp = self.http.get(api_url, params=params, headers=headers)
        if not resp:
            return []

        try:
            data = resp.json()
            items = data.get("searchContent", {}).get("presenter", {}).get("products", [])
            results = []
            for item in items:
                results.append({
                    "title": item.get("title"),
                    "price": item.get("price"),
                    "was_price": item.get("wasPrice"),
                    "rating": item.get("rating", {}).get("averageRating"),
                    "reviews": item.get("rating", {}).get("numberOfReviews"),
                    "seller": item.get("sellerName"),
                    "url": f"{self.base_url}/ip/{item.get('id')}",
                })
            return results
        except Exception:
            # fallback: 解析 HTML
            return self._parse_search_html(resp.text)

    def product(self, url: str) -> dict:
        if not url.startswith("http"):
            url = f"{self.base_url}/ip/{url}"

        resp = self.http.get(url, headers=self.get_headers())
        if not resp or resp.status_code != 200:
            return {}

        soup = BeautifulSoup(resp.text, "lxml")

        title = soup.select_one("h1[itemprop='name'], h1.prod-ProductTitle")
        price = soup.select_one("[itemprop='price'], .price-characteristic")
        description = soup.select_one("[itemprop='description'], .dangerous-html")

        return {
            "title": title.get_text(strip=True) if title else None,
            "price": price.get("content") or price.get_text(strip=True) if price else None,
            "description": description.get_text(strip=True) if description else None,
            "url": url,
            "platform": "walmart",
        }

    def _parse_search_html(self, html: str) -> list[dict]:
        soup = BeautifulSoup(html, "lxml")
        results = []
        for item in soup.select("[data-testid='list-view'], .search-result-gridview-item"):
            title = item.select_one("[data-automation-id='product-title'], a.product-title-link")
            price = item.select_one("[itemprop='price'], .price-main-block span")
            results.append({
                "title": title.get_text(strip=True) if title else None,
                "price": price.get_text(strip=True) if price else None,
            })
        return results
