# 调用示例

## 1. 基础搜索

```bash
# Amazon 搜索
python -m src.cli --platform amazon --action search --query "bluetooth headphones" --format json

# eBay 搜索
python -m src.cli --platform ebay --action search --query "vintage watch" --format csv

# Etsy 搜索
python -m src.cli --platform etsy --action search --query "handmade jewelry" --format excel
```

## 2. 获取商品详情

```bash
python -m src.cli --platform amazon --action product --url "https://www.amazon.com/dp/B0EXAMPLE" --format json
python -m src.cli --platform etsy --action product --url "https://www.etsy.com/listing/123456" --format csv
```

## 3. 多站点搜索

```bash
# Shopee 新加坡站
python -m src.cli --platform shopee --action search --query "phone case" --site sg --format json

# Shopee 马来西亚站
python -m src.cli --platform shopee --action search --query "phone case" --site my --format json

# eBay 德国站
python -m src.cli --platform ebay --action search --query "auto parts" --site de --format json

# Mercado Libre 巴西站
python -m src.cli --platform mercadolibre --action search --query "celular" --site br --format json
```

## 4. 使用代理

```bash
# 使用 BrightData 代理
python -m src.cli --platform amazon --action search --query "gaming mouse" --proxy brightdata --format csv

# 使用 ScraperAPI 代理
python -m src.cli --platform walmart --action search --query "laptop" --proxy scraperapi --format json
```

## 5. Agent 集成示例

```python
import subprocess
import json

# 搜索 Amazon 商品
result = subprocess.run(
    ["python", "-m", "src.cli",
     "--platform", "amazon",
     "--action", "search",
     "--query", "wireless earbuds",
     "--format", "json"],
    capture_output=True, text=True, cwd="/path/to/跨境电商数据获取"
)

print(result.stdout)
# 输出: 已导出 JSON: /path/output/amazon_search_20240101_120000.json (20 条记录)
#       完成! 共获取 20 条数据
```
