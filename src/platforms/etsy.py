"""Etsy 抓取器"""

from bs4 import BeautifulSoup
from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper


class EtsyScraper(BaseScraper):
    """Etsy 商品数据抓取"""

    BASE_URL = "https://www.etsy.com"
    DEFAULT_METHOD = "http"

    def __init__(self, proxy_manager=None):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)

    def search(self, query: str, **kwargs) -> list[dict]:
        page = kwargs.get("page", 1)
        sort_by = kwargs.get("sort_by", "relevancy")

        url = f"{self.base_url}/search"
        params = {
            "q": query,
            "page": page,
            "ref": "search_bar",
            "order": sort_by,
        }

        resp = self.http.get(url, params=params, headers=self.get_headers())
        if not resp or resp.status_code != 200:
            return []

        return self._parse_search_results(resp.text)

    def product(self, url: str) -> dict:
        if not url.startswith("http"):
            url = f"{self.base_url}/listing/{url}"

        resp = self.http.get(url, headers=self.get_headers())
        if not resp or resp.status_code != 200:
            return {}

        return self._parse_product(resp.text, url)

    def _parse_search_results(self, html: str) -> list[dict]:
        soup = BeautifulSoup(html, "lxml")
        results = []

        for item in soup.select("[data-listing-id], .v2-listing-card"):
            try:
                title_elem = item.select_one(".v2-listing-card__info .v2-listing-card__title, "
                                             "h3 a, .listing-link")
                price_elem = item.select_one(".currency-value, .lc-price .currency-value")
                shop_elem = item.select_one(".v2-listing-card__shop, .shop-name")
                rating_elem = item.select_one(".stars-svg, .rating-icon")
                link_elem = item.select_one("a.listing-link, a[href*='/listing/']")

                results.append({
                    "title": title_elem.get_text(strip=True) if title_elem else None,
                    "price": price_elem.get_text(strip=True) if price_elem else None,
                    "shop": shop_elem.get_text(strip=True) if shop_elem else None,
                    "rating": rating_elem.get("aria-label") if rating_elem else None,
                    "url": link_elem.get("href") if link_elem else None,
                    "listing_id": item.get("data-listing-id"),
                })
            except Exception:
                continue

        return results

    def _parse_product(self, html: str, url: str) -> dict:
        soup = BeautifulSoup(html, "lxml")

        title = soup.select_one("h1[data-buy-box-listing-title], h1")
        price = soup.select_one("[data-buy-box-region='price'] .currency-value, .wt-text-title-03")
        description = soup.select_one("[data-product-details-description-text], #description-text")
        shop = soup.select_one("[data-shop-name], .shop-name-and-icon-container a")

        return {
            "title": title.get_text(strip=True) if title else None,
            "price": price.get_text(strip=True) if price else None,
            "description": description.get_text(strip=True) if description else None,
            "shop": shop.get_text(strip=True) if shop else None,
            "url": url,
            "platform": "etsy",
        }
