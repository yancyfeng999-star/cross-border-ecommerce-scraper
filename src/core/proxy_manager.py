"""代理管理器 — 支持 BrightData、ScraperAPI、Oxylabs"""

import json
import random
import os
from pathlib import Path
from typing import Optional


class ProxyManager:
    """代理池管理，支持多种第三方代理服务"""

    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.provider = self.config.get("active_provider", None)

    def _load_config(self, config_path: Optional[str] = None) -> dict:
        """加载代理配置"""
        if config_path and os.path.exists(config_path):
            with open(config_path, "r") as f:
                return json.load(f)

        # 尝试从默认位置加载
        default_paths = [
            Path(__file__).parent.parent.parent / "config" / "proxy.json",
            Path("config/proxy.json"),
        ]
        for p in default_paths:
            if p.exists():
                with open(p, "r") as f:
                    return json.load(f)
        return {}

    def get_proxy(self) -> Optional[dict]:
        """获取代理配置，返回 requests/httpx 格式的 proxy dict"""
        if not self.provider or self.provider not in self.config:
            return None

        provider_config = self.config[self.provider]

        if self.provider == "brightdata":
            host = provider_config.get("host", "brd.superproxy.io")
            port = provider_config.get("port", 22225)
            username = provider_config.get("username", "")
            password = provider_config.get("password", "")
            return {
                "http": f"http://{username}:{password}@{host}:{port}",
                "https": f"http://{username}:{password}@{host}:{port}",
            }

        elif self.provider == "scraperapi":
            api_key = provider_config.get("api_key", "")
            return {
                "http": f"http://scraperapi:{api_key}@proxy-server.scraperapi.com:8001",
                "https": f"http://scraperapi:{api_key}@proxy-server.scraperapi.com:8001",
            }

        elif self.provider == "oxylabs":
            host = provider_config.get("host", "pr.oxylabs.io")
            port = provider_config.get("port", 7777)
            username = provider_config.get("username", "")
            password = provider_config.get("password", "")
            return {
                "http": f"http://{username}:{password}@{host}:{port}",
                "https": f"http://{username}:{password}@{host}:{port}",
            }

        # 自定义代理列表
        elif self.provider == "custom":
            proxies = provider_config.get("proxies", [])
            if proxies:
                chosen = random.choice(proxies)
                return {"http": chosen, "https": chosen}

        return None

    def get_playwright_proxy(self) -> Optional[dict]:
        """获取 Playwright 格式的代理配置"""
        if not self.provider or self.provider not in self.config:
            return None

        provider_config = self.config[self.provider]

        if self.provider == "brightdata":
            host = provider_config.get("host", "brd.superproxy.io")
            port = provider_config.get("port", 22225)
            return {
                "server": f"http://{host}:{port}",
                "username": provider_config.get("username", ""),
                "password": provider_config.get("password", ""),
            }

        elif self.provider == "scraperapi":
            api_key = provider_config.get("api_key", "")
            return {
                "server": "http://proxy-server.scraperapi.com:8001",
                "username": "scraperapi",
                "password": api_key,
            }

        elif self.provider == "oxylabs":
            host = provider_config.get("host", "pr.oxylabs.io")
            port = provider_config.get("port", 7777)
            return {
                "server": f"http://{host}:{port}",
                "username": provider_config.get("username", ""),
                "password": provider_config.get("password", ""),
            }

        elif self.provider == "custom":
            proxies = provider_config.get("proxies", [])
            if proxies:
                chosen = random.choice(proxies)
                return {"server": chosen}

        return None

    def is_enabled(self) -> bool:
        """是否启用了代理"""
        return self.provider is not None and self.provider in self.config
