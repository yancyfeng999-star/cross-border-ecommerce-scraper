"""Mercado Libre 抓取器"""

from bs4 import BeautifulSoup
from ..core.base_scraper import BaseScraper
from ..core.http_scraper import HttpScraper


class MercadoLibreScraper(BaseScraper):
    """Mercado Libre 商品数据抓取 — 支持多国家站点"""

    DEFAULT_METHOD = "http"

    SITES = {
        "mx": "https://www.mercadolibre.com.mx",
        "ar": "https://www.mercadolibre.com.ar",
        "br": "https://www.mercadolivre.com.br",
        "co": "https://www.mercadolibre.com.co",
        "cl": "https://www.mercadolibre.cl",
        "pe": "https://www.mercadolibre.com.pe",
    }

    def __init__(self, proxy_manager=None, site="mx"):
        super().__init__(proxy_manager)
        self.http = HttpScraper(proxy_manager)
        self.site = site
        self.base_url = self.SITES.get(site, self.SITES["mx"])

    def search(self, query: str, **kwargs) -> list[dict]:
        page = kwargs.get("page", 1)
        offset = (page - 1) * 48

        url = f"{self.base_url}/search"
        params = {
            "q": query,
            "offset": offset,
        }

        resp = self.http.get(url, params=params, headers=self.get_headers())
        if not resp or resp.status_code != 200:
            return []

        return self._parse_search_results(resp.text)

    def product(self, url: str) -> dict:
        if not url.startswith("http"):
            url = f"{self.base_url}/{url}"

        resp = self.http.get(url, headers=self.get_headers())
        if not resp or resp.status_code != 200:
            return {}

        return self._parse_product(resp.text, url)

    def _parse_search_results(self, html: str) -> list[dict]:
        soup = BeautifulSoup(html, "lxml")
        results = []

        for item in soup.select(".ui-search-layout__item, .ui-search-result"):
            try:
                title_elem = item.select_one(
                    ".ui-search-item__title, .poly-component__title a"
                )
                price_elem = item.select_one(
                    ".andes-money-amount__fraction, .poly-price__current .andes-money-amount__fraction"
                )
                link_elem = item.select_one("a.ui-search-link, a.poly-component__title")

                results.append({
                    "title": title_elem.get_text(strip=True) if title_elem else None,
                    "price": price_elem.get_text(strip=True) if price_elem else None,
                    "url": link_elem.get("href") if link_elem else None,
                })
            except Exception:
                continue

        return results

    def _parse_product(self, html: str, url: str) -> dict:
        soup = BeautifulSoup(html, "lxml")

        title = soup.select_one("h1.ui-pdp-title, h1")
        price = soup.select_one(
            ".andes-money-amount__fraction, .ui-pdp-price__second-line .andes-money-amount__fraction"
        )
        description = soup.select_one(".ui-pdp-description__content")

        return {
            "title": title.get_text(strip=True) if title else None,
            "price": price.get_text(strip=True) if price else None,
            "description": description.get_text(strip=True) if description else None,
            "url": url,
            "platform": "mercadolibre",
        }
