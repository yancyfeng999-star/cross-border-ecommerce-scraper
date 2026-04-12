"""数据导出模块 — 支持 CSV、Excel、JSON、SQLite"""

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd


class DataExporter:
    """将抓取结果导出为多种格式"""

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = output_dir or str(
            Path(__file__).parent.parent.parent / "output"
        )
        os.makedirs(self.output_dir, exist_ok=True)

    def export(
        self,
        data: list[dict],
        platform: str,
        action: str,
        fmt: str = "json",
        filename: Optional[str] = None,
    ) -> str:
        """导出数据

        Args:
            data: 要导出的数据列表
            platform: 平台名称
            action: 操作类型（search/product/reviews 等）
            fmt: 输出格式（csv/excel/json/sqlite）
            filename: 自定义文件名（不含扩展名）

        Returns:
            输出文件的路径
        """
        if not data:
            print("警告: 没有数据可导出")
            return ""

        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{platform}_{action}_{timestamp}"

        fmt = fmt.lower()

        if fmt == "json":
            return self._export_json(data, filename)
        elif fmt == "csv":
            return self._export_csv(data, filename)
        elif fmt == "excel":
            return self._export_excel(data, filename)
        elif fmt == "sqlite":
            return self._export_sqlite(data, platform, filename)
        else:
            raise ValueError(f"不支持的导出格式: {fmt}，支持: csv, excel, json, sqlite")

    def _export_json(self, data: list[dict], filename: str) -> str:
        filepath = os.path.join(self.output_dir, f"{filename}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"已导出 JSON: {filepath} ({len(data)} 条记录)")
        return filepath

    def _export_csv(self, data: list[dict], filename: str) -> str:
        filepath = os.path.join(self.output_dir, f"{filename}.csv")
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False, encoding="utf-8-sig")
        print(f"已导出 CSV: {filepath} ({len(data)} 条记录)")
        return filepath

    def _export_excel(self, data: list[dict], filename: str) -> str:
        filepath = os.path.join(self.output_dir, f"{filename}.xlsx")
        df = pd.DataFrame(data)
        df.to_excel(filepath, index=False, engine="openpyxl")
        print(f"已导出 Excel: {filepath} ({len(data)} 条记录)")
        return filepath

    def _export_sqlite(self, data: list[dict], platform: str, filename: str) -> str:
        filepath = os.path.join(self.output_dir, f"{filename}.db")
        table_name = f"{platform}_data"

        conn = sqlite3.connect(filepath)
        df = pd.DataFrame(data)
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        conn.close()

        print(f"已导出 SQLite: {filepath} 表: {table_name} ({len(data)} 条记录)")
        return filepath
