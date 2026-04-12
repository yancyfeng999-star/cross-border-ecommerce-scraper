"""Shopee 抓取器"""

from bs4 import BeautifulSoup
from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper


class ShopeeScraper(BaseScraper):
    """Shopee 商品数据抓取 — 支持多站点"""

    DEFAULT_METHOD = "http"

    SITES = {
        "sg": "https://shopee.sg",
        "my": "https://shopee.com.my",
        "th": "https://shopee.co.th",
        "vn": "https://shopee.vn",
        "ph": "https://shopee.ph",
        "id": "https://shopee.co.id",
        "br": "https://shopee.com.br",
        "tw": "https://shopee.tw",
    }

    def __init__(self, proxy_manager=None, site="sg"):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)
        self.site = site
        self.base_url = self.SITES.get(site, self.SITES["sg"])

    def search(self, query: str, **kwargs) -> list[dict]:
        page = kwargs.get("page", 0)
        limit = kwargs.get("limit", 20)

        # Shopee 提供搜索 API
        api_url = f"{self.base_url}/api/v4/search/search_items"
        params = {
            "by": "relevancy",
            "keyword": query,
            "limit": limit,
            "newest": page * limit,
            "order": "desc",
            "page_type": "search",
            "scenario": "PAGE_GLOBAL_SEARCH",
            "version": 2,
        }

        headers = self.get_headers()
        headers["Referer"] = f"{self.base_url}/search?keyword={query}"
        headers["X-Requested-With"] = "XMLHttpRequest"
        headers["Accept"] = "application/json"

        resp = self.http.get(api_url, params=params, headers=headers)
        if not resp:
            return []

        try:
            data = resp.json()
            items = data.get("items", [])
            results = []
            for item in items:
                info = item.get("item_basic", item)
                results.append({
                    "title": info.get("name"),
                    "price": info.get("price") or info.get("price_min"),
                    "price_before_discount": info.get("price_before_discount"),
                    "rating": info.get("item_rating", {}).get("rating_star"),
                    "sold": info.get("sold"),
                    "shop_name": info.get("shop_name"),
                    "item_id": info.get("itemid"),
                    "shop_id": info.get("shopid"),
                    "url": f"{self.base_url}-i.{info.get('shopid')}.{info.get('itemid')}",
                })
            return results
        except Exception:
            return []

    def product(self, url: str) -> dict:
        # 尝试通过 API 获取商品详情
        import re

        match = re.search(r"-i\.(\d+)\.(\d+)", url)
        if match:
            shop_id, item_id = match.groups()
            api_url = f"{self.base_url}/api/v4/item/get"
            params = {"itemid": item_id, "shopid": shop_id}
            headers = self.get_headers()
            headers["Accept"] = "application/json"

            resp = self.http.get(api_url, params=params, headers=headers)
            if resp:
                try:
                    data = resp.json().get("data", {})
                    return {
                        "title": data.get("name"),
                        "price": data.get("price"),
                        "description": data.get("description"),
                        "rating": data.get("item_rating", {}).get("rating_star"),
                        "images": [img for img in data.get("images", [])],
                        "shop_name": data.get("shop_name"),
                        "platform": "shopee",
                        "url": url,
                    }
                except Exception:
                    pass
        return {}
