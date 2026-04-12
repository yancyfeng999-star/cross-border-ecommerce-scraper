from .amazon import AmazonScraper
from .tiktok_shop import TikTokShopScraper
from .shopee import ShopeeScraper
from .lazada import LazadaScraper
from .ebay import EbayScraper
from .aliexpress import AliExpressScraper
from .temu import TemuScraper
from .walmart import WalmartScraper
from .etsy import EtsyScraper
from .mercadolibre import MercadoLibreScraper

PLATFORM_SCRAPERS = {
    "amazon": AmazonScraper,
    "tiktok_shop": TikTokShopScraper,
    "shopee": ShopeeScraper,
    "lazada": LazadaScraper,
    "ebay": EbayScraper,
    "aliexpress": AliExpressScraper,
    "temu": TemuScraper,
    "walmart": WalmartScraper,
    "etsy": EtsyScraper,
    "mercadolibre": MercadoLibreScraper,
}
