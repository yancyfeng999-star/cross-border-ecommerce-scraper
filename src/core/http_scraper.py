"""HTTP 请求抓取器 — 基于 httpx 的轻量级抓取"""

import httpx
from typing import Optional
from .base_scraper import BaseScraper


class HttpScraper:
    """HTTP 请求封装，提供基础的 GET/POST 能力"""

    def __init__(self, proxy_manager=None):
        self.proxy_manager = proxy_manager

    def get(
        self,
        url: str,
        headers: Optional[dict] = None,
        params: Optional[dict] = None,
        timeout: int = 30,
        retries: int = 3,
    ) -> Optional[httpx.Response]:
        """发送 GET 请求，支持代理和重试

        Args:
            url: 目标 URL
            headers: 请求头
            params: 查询参数
            timeout: 超时时间（秒）
            retries: 重试次数

        Returns:
            httpx.Response 或 None
        """
        if not headers:
            headers = self._default_headers()

        for attempt in range(retries):
            try:
                proxy = self._get_proxy_url()
                client_kwargs = {"timeout": timeout, "follow_redirects": True}
                if proxy:
                    client_kwargs["proxy"] = proxy

                with httpx.Client(**client_kwargs) as client:
                    resp = client.get(url, headers=headers, params=params)
                    if resp.status_code == 200:
                        return resp
                    elif resp.status_code == 429:
                        import time
                        time.sleep(2 ** attempt)
                        continue
                    elif resp.status_code in (403, 503):
                        import time
                        time.sleep(2 ** attempt)
                        continue
                    else:
                        return resp
            except (httpx.TimeoutException, httpx.NetworkError):
                if attempt == retries - 1:
                    raise
                import time
                time.sleep(1)

        return None

    def post(
        self,
        url: str,
        headers: Optional[dict] = None,
        json_data: Optional[dict] = None,
        data: Optional[dict] = None,
        timeout: int = 30,
    ) -> Optional[httpx.Response]:
        """发送 POST 请求"""
        if not headers:
            headers = self._default_headers()

        proxy = self._get_proxy_url()
        client_kwargs = {"timeout": timeout, "follow_redirects": True}
        if proxy:
            client_kwargs["proxy"] = proxy

        try:
            with httpx.Client(**client_kwargs) as client:
                return client.post(url, headers=headers, json=json_data, data=data)
        except (httpx.TimeoutException, httpx.NetworkError):
            return None

    def _get_proxy_url(self) -> Optional[str]:
        """从代理管理器获取代理 URL"""
        if self.proxy_manager:
            proxy_config = self.proxy_manager.get_proxy()
            if proxy_config:
                return proxy_config.get("http")
        return None

    @staticmethod
    def _default_headers() -> dict:
        return {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }
