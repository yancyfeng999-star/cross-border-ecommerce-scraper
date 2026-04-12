"""Playwright 无头浏览器抓取器 — 处理 JS 渲染和反爬"""

import json
import asyncio
from typing import Optional
from contextlib import asynccontextmanager


@asynccontextmanager
async def get_browser(proxy_manager=None):
    """创建浏览器上下文，自动管理生命周期"""
    from playwright.async_api import async_playwright

    pw = await async_playwright().start()
    proxy_config = None
    if proxy_manager:
        proxy_config = proxy_manager.get_playwright_proxy()

    browser = await pw.chromium.launch(headless=True)
    context = await browser.new_context(
        proxy=proxy_config,
        user_agent=(
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        viewport={"width": 1920, "height": 1080},
        locale="en-US",
    )
    try:
        yield context
    finally:
        await context.close()
        await browser.close()
        await pw.stop()


class BrowserScraper:
    """Playwright 无头浏览器抓取封装"""

    def __init__(self, proxy_manager=None):
        self.proxy_manager = proxy_manager

    async def fetch(self, url: str, wait_for: Optional[str] = None, timeout: int = 30000) -> str:
        """获取页面 HTML 内容

        Args:
            url: 目标 URL
            wait_for: 等待某个 CSS 选择器出现后再获取内容
            timeout: 超时时间（毫秒）

        Returns:
            页面 HTML 字符串
        """
        async with get_browser(self.proxy_manager) as context:
            page = await context.new_page()
            try:
                await page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                if wait_for:
                    await page.wait_for_selector(wait_for, timeout=timeout)
                # 模拟人类行为：随机滚动
                await page.mouse.wheel(0, 300)
                await page.wait_for_timeout(1000)
                return await page.content()
            finally:
                await page.close()

    async def fetch_and_extract(
        self,
        url: str,
        selectors: dict,
        wait_for: Optional[str] = None,
        timeout: int = 30000,
    ) -> dict:
        """获取页面并通过选择器提取数据

        Args:
            url: 目标 URL
            selectors: CSS 选择器映射，如 {"title": "h1.title", "price": ".price"}
            wait_for: 等待元素
            timeout: 超时时间

        Returns:
            提取的数据 dict
        """
        async with get_browser(self.proxy_manager) as context:
            page = await context.new_page()
            try:
                await page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                if wait_for:
                    await page.wait_for_selector(wait_for, timeout=timeout)
                await page.mouse.wheel(0, 300)
                await page.wait_for_timeout(1000)

                result = {}
                for key, selector in selectors.items():
                    try:
                        elem = await page.query_selector(selector)
                        if elem:
                            result[key] = await elem.inner_text()
                        else:
                            result[key] = None
                    except Exception:
                        result[key] = None
                return result
            finally:
                await page.close()

    async def fetch_multiple(
        self,
        url: str,
        item_selector: str,
        fields: dict,
        scroll_times: int = 3,
        timeout: int = 30000,
    ) -> list[dict]:
        """获取列表页多个商品数据

        Args:
            url: 列表页 URL
            item_selector: 单个商品的 CSS 选择器
            fields: 字段选择器映射，如 {"title": ".title", "price": ".price"}
            scroll_times: 滚动次数（用于懒加载页面）
            timeout: 超时时间

        Returns:
            商品数据列表
        """
        async with get_browser(self.proxy_manager) as context:
            page = await context.new_page()
            try:
                await page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                await page.wait_for_timeout(2000)

                # 模拟滚动加载更多内容
                for _ in range(scroll_times):
                    await page.mouse.wheel(0, 800)
                    await page.wait_for_timeout(1000)

                items = await page.query_selector_all(item_selector)
                results = []
                for item in items:
                    entry = {}
                    for field_name, field_selector in fields.items():
                        try:
                            elem = await item.query_selector(field_selector)
                            if elem:
                                entry[field_name] = await elem.inner_text()
                            else:
                                entry[field_name] = None
                        except Exception:
                            entry[field_name] = None
                    # 获取链接
                    try:
                        link_elem = await item.query_selector("a")
                        if link_elem:
                            entry["url"] = await link_elem.get_attribute("href")
                    except Exception:
                        pass
                    results.append(entry)
                return results
            finally:
                await page.close()

    def fetch_sync(self, url: str, **kwargs) -> str:
        """同步版本的 fetch"""
        return asyncio.get_event_loop().run_until_complete(self.fetch(url, **kwargs))

    def fetch_multiple_sync(self, url: str, **kwargs) -> list[dict]:
        """同步版本的 fetch_multiple"""
        return asyncio.get_event_loop().run_until_complete(
            self.fetch_multiple(url, **kwargs)
        )
