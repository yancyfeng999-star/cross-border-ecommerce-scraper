"""跨境电商数据获取 — 统一命令行入口

用法示例:
    python -m src.cli --platform etsy --action search --query "handmade ring" --format json
    python -m src.cli --platform amazon --action product --url "https://..." --format csv
    python -m src.cli --platform shopee --action search --query "phone case" --site sg --format excel
    python -m src.cli --platform ebay --action search --query "vintage watch" --proxy brightdata --format csv
"""

import argparse
import sys
import os

# 确保 src 包可导入
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.platforms import PLATFORM_SCRAPERS
from src.core.proxy_manager import ProxyManager
from src.core.exporter import DataExporter


def main():
    parser = argparse.ArgumentParser(
        description="跨境电商数据获取工具 — 支持 10 大电商平台",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--platform", "-p",
        required=True,
        choices=list(PLATFORM_SCRAPERS.keys()),
        help="目标平台",
    )
    parser.add_argument(
        "--action", "-a",
        required=True,
        choices=["search", "product", "category", "reviews"],
        help="操作类型: search(搜索商品), product(商品详情), category(分类列表), reviews(评论)",
    )
    parser.add_argument("--query", "-q", help="搜索关键词 (search 操作必填)")
    parser.add_argument("--url", "-u", help="目标 URL (product/reviews 操作)")
    parser.add_argument("--category", "-c", help="分类名称或 URL (category 操作)")
    parser.add_argument("--page", type=int, default=1, help="页码 (默认: 1)")
    parser.add_argument(
        "--format", "-f",
        default="json",
        choices=["csv", "excel", "json", "sqlite"],
        help="输出格式 (默认: json)",
    )
    parser.add_argument("--site", "-s", help="站点 (如 shopee: sg/my/th, ebay: com/co.uk)")
    parser.add_argument("--proxy", help="代理服务 (brightdata/scraperapi/oxylabs)")
    parser.add_argument("--method", "-m", choices=["http", "browser"], help="抓取方法覆盖")
    parser.add_argument("--output", "-o", help="自定义输出文件名 (不含扩展名)")
    parser.add_argument("--stdout", action="store_true", help="将 JSON 结果输出到 stdout（供 agent 调用）")

    args = parser.parse_args()

    # 参数校验
    if args.action == "search" and not args.query:
        parser.error("search 操作需要 --query 参数")
    if args.action == "product" and not args.url:
        parser.error("product 操作需要 --url 参数")
    if args.action == "reviews" and not args.url:
        parser.error("reviews 操作需要 --url 参数")
    if args.action == "category" and not (args.category or args.url):
        parser.error("category 操作需要 --category 或 --url 参数")

    # 初始化代理
    proxy_manager = None
    if args.proxy:
        proxy_manager = ProxyManager()
        proxy_manager.provider = args.proxy
        if not proxy_manager.is_enabled():
            print(f"警告: 代理 '{args.proxy}' 未在 config/proxy.json 中配置，将不使用代理")
            proxy_manager = None

    # 初始化平台抓取器
    scraper_class = PLATFORM_SCRAPERS[args.platform]
    scraper_kwargs = {"proxy_manager": proxy_manager}

    # 多站点平台传入 site 参数
    if args.site:
        scraper_kwargs["site"] = args.site

    scraper = scraper_class(**scraper_kwargs)

    # 执行抓取
    print(f"开始抓取: 平台={args.platform} 操作={args.action}")
    data = []

    try:
        if args.action == "search":
            data = scraper.search(args.query, page=args.page)
        elif args.action == "product":
            data = scraper.product(args.url)
            if isinstance(data, dict):
                data = [data]
        elif args.action == "category":
            target_url = args.url or args.category
            data = scraper.category(target_url, page=args.page)
        elif args.action == "reviews":
            data = scraper.reviews(args.url, page=args.page)
    except NotImplementedError as e:
        print(f"错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"抓取失败: {e}")
        sys.exit(1)

    if not data:
        print("未获取到数据")
        sys.exit(0)

    # 导出数据
    exporter = DataExporter()
    output_path = exporter.export(
        data=data,
        platform=args.platform,
        action=args.action,
        fmt=args.format,
        filename=args.output,
    )

    if args.stdout and args.format == "json":
        with open(output_path, "r", encoding="utf-8") as f:
            print(f.read())
        if not args.output:
            os.remove(output_path)
    else:
        print(f"完成! 共获取 {len(data)} 条数据")
        print(f"输出文件: {output_path}")


if __name__ == "__main__":
    main()
