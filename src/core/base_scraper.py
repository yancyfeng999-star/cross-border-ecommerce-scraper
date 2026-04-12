"""抓取器基类 — 所有平台抓取器必须继承此类"""

from abc import ABC, abstractmethod
from typing import Optional


class BaseScraper(ABC):
    """跨境电商平台数据抓取基类

    所有平台适配器需要继承此类并实现至少一个抓取方法。
    """

    def __init__(self, proxy_manager=None):
        self.proxy_manager = proxy_manager

    @abstractmethod
    def search(self, query: str, **kwargs) -> list[dict]:
        """搜索商品

        Args:
            query: 搜索关键词
            **kwargs: 额外参数（page, sort_by, price_min, price_max 等）

        Returns:
            商品列表，每个商品为 dict
        """
        ...

    def product(self, url: str) -> dict:
        """获取单个商品详情

        Args:
            url: 商品页面 URL

        Returns:
            商品详情 dict
        """
        raise NotImplementedError(f"{self.__class__.__name__} 不支持 product 操作")

    def category(self, url: str, **kwargs) -> list[dict]:
        """获取分类下的商品列表

        Args:
            url: 分类页面 URL
            **kwargs: 额外参数（page, sort_by 等）

        Returns:
            商品列表
        """
        raise NotImplementedError(f"{self.__class__.__name__} 不支持 category 操作")

    def reviews(self, url: str, **kwargs) -> list[dict]:
        """获取商品评论

        Args:
            url: 商品页面 URL
            **kwargs: 额外参数（page, limit 等）

        Returns:
            评论列表
        """
        raise NotImplementedError(f"{self.__class__.__name__} 不支持 reviews 操作")

    def get_proxy(self) -> Optional[dict]:
        """获取代理配置"""
        if self.proxy_manager:
            return self.proxy_manager.get_proxy()
        return None

    def get_headers(self) -> dict:
        """获取请求头"""
        return {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
        }
