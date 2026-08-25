

# 跨境电商数据获取工具

通用跨境电商数据抓取工具，支持 10 大电商平台，可被任何 Agent/框架通过命令行调用。

## 支持平台

| 平台 | 关键字 | 多站点 |
|------|--------|--------|
| Amazon | `amazon` | com, co.uk, de, co.jp, fr, it, es, ca |
| TikTok Shop | `tiktok_shop` | - |
| Shopee | `shopee` | sg, my, th, vn, ph, id, br, tw |
| Lazada | `lazada` | sg, my, th, vn, ph, id |
| eBay | `ebay` | com, co.uk, de, au |
| AliExpress | `aliexpress` | - |
| Temu | `temu` | - |
| Walmart | `walmart` | - |
| Etsy | `etsy` | - |
| Mercado Libre | `mercadolibre` | mx, ar, br, co, cl, pe |

## 安装

```bash
pip install -r requirements.txt
playwright install chromium
```

## 快速使用

```bash
# 搜索商品
python -m src.cli --platform amazon --action search --query "wireless earbuds" --format json

# 获取商品详情
python -m src.cli --platform etsy --action product --url "https://www.etsy.com/listing/123456" --format csv

# 指定站点搜索
python -m src.cli --platform shopee --action search --query "phone case" --site sg --format excel

# 使用代理
python -m src.cli --platform ebay --action search --query "vintage watch" --proxy brightdata --format csv
```

## 代理配置

1. 复制配置模板：
   ```bash
   cp config/proxy.example.json config/proxy.json
   ```

2. 编辑 `config/proxy.json`，填入你的代理服务信息：
   - **BrightData**: 填入 `username` 和 `password`
   - **ScraperAPI**: 填入 `api_key`
   - **Oxylabs**: 填入 `username` 和 `password`
   - **自定义**: 填入代理 URL 列表

3. 设置 `active_provider` 为你使用的代理服务名称

## 输出格式

- `json` — 结构化 JSON 文件
- `csv` — CSV 文件（UTF-8 with BOM，Excel 可直接打开）
- `excel` — Excel (.xlsx) 文件
- `sqlite` — SQLite 数据库

输出文件保存在 `output/` 目录。

## 被 Agent 调用

任何 Agent 都可以通过命令行调用此工具：

```bash
python -m src.cli --platform <平台> --action <操作> [参数...] --format <格式>
```

返回值：命令执行后在 `output/` 目录生成结果文件，控制台输出文件路径；添加 `--stdout`（仅 `--format json`）可将 JSON 结果直接输出到 stdout，未指定 `--output` 时不保留导出文件。
