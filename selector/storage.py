"""数据存储模块

提供 SQLite 本地存储，支持缓存数据和增量刷新。
"""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd


class Storage:
    """数据存储类

    使用 SQLite 本地存储选股结果和缓存数据。

    使用示例:
        >>> storage = Storage()
        >>> storage.save_result("2024-01-01", results)
        >>> results = storage.get_results("2024-01-01")
    """

    def __init__(self, db_path: Optional[str] = None):
        """初始化存储

        Args:
            db_path: 数据库路径，默认使用项目根目录下的 selector.db
        """
        if db_path is None:
            # 使用项目根目录
            base_dir = Path(__file__).parent.parent
            db_path = base_dir / "data" / "selector.db"

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self._init_db()

    def _init_db(self):
        """初始化数据库表"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        # 选股结果表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                code TEXT NOT NULL,
                name TEXT,
                score REAL,
                factors TEXT,
                meet_conditions TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(date, code)
            )
        """)

        # 因子缓存表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS factor_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                factor_name TEXT NOT NULL,
                value TEXT,
                updated_at TEXT NOT NULL,
                UNIQUE(symbol, factor_name)
            )
        """)

        # 股票元数据表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_meta (
                code TEXT PRIMARY KEY,
                name TEXT,
                industry TEXT,
                market TEXT,
                updated_at TEXT
            )
        """)

        conn.commit()
        conn.close()

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        return sqlite3.connect(str(self.db_path))

    def save_result(self, date: str, results: List[Dict[str, Any]]):
        """保存选股结果

        Args:
            date: 选股日期，格式 YYYY-MM-DD
            results: 选股结果列表
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        for result in results:
            factors_json = json.dumps(result.get("factors", {}), ensure_ascii=False)
            meet_conditions_json = json.dumps(result.get("meet_conditions", []), ensure_ascii=False)

            cursor.execute("""
                INSERT OR REPLACE INTO results
                (date, code, name, score, factors, meet_conditions, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                date,
                result.get("code", ""),
                result.get("name", ""),
                result.get("score", 0.0),
                factors_json,
                meet_conditions_json,
                datetime.now().isoformat()
            ))

        conn.commit()
        conn.close()

    def get_results(self,
                    date: Optional[str] = None,
                    limit: int = 100) -> List[Dict[str, Any]]:
        """获取选股结果

        Args:
            date: 日期筛选，格式 YYYY-MM-DD
            limit: 返回数量限制

        Returns:
            选股结果列表
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        if date:
            cursor.execute("""
                SELECT date, code, name, score, factors, meet_conditions
                FROM results
                WHERE date = ?
                ORDER BY score DESC
                LIMIT ?
            """, (date, limit))
        else:
            cursor.execute("""
                SELECT date, code, name, score, factors, meet_conditions
                FROM results
                ORDER BY date DESC, score DESC
                LIMIT ?
            """, (limit,))

        rows = cursor.fetchall()
        conn.close()

        results = []
        for row in rows:
            results.append({
                "date": row[0],
                "code": row[1],
                "name": row[2],
                "score": row[3],
                "factors": json.loads(row[4]) if row[4] else {},
                "meet_conditions": json.loads(row[5]) if row[5] else []
            })

        return results

    def delete_results(self, date: str):
        """删除指定日期的选股结果

        Args:
            date: 日期，格式 YYYY-MM-DD
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM results WHERE date = ?", (date,))
        conn.commit()
        conn.close()

    def save_factor_cache(self,
                         symbol: str,
                         factor_name: str,
                         value: Any):
        """保存因子缓存

        Args:
            symbol: 股票代码
            factor_name: 因子名称
            value: 因子值
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        value_json = json.dumps(value, ensure_ascii=False) if not isinstance(value, (int, float, str, bool, type(None))) else str(value)

        cursor.execute("""
            INSERT OR REPLACE INTO factor_cache
            (symbol, factor_name, value, updated_at)
            VALUES (?, ?, ?, ?)
        """, (symbol, factor_name, value_json, datetime.now().isoformat()))

        conn.commit()
        conn.close()

    def get_factor_cache(self,
                        symbol: str,
                        factor_name: str) -> Optional[Any]:
        """获取因子缓存

        Args:
            symbol: 股票代码
            factor_name: 因子名称

        Returns:
            缓存的因子值，如果不存在则返回 None
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT value, updated_at
            FROM factor_cache
            WHERE symbol = ? AND factor_name = ?
        """, (symbol, factor_name))

        row = cursor.fetchone()
        conn.close()

        if row is None:
            return None

        try:
            return json.loads(row[0])
        except (json.JSONDecodeError, TypeError):
            return row[0]

    def clear_factor_cache(self, older_than_days: Optional[int] = None):
        """清除因子缓存

        Args:
            older_than_days: 只清除指定天数前的缓存，None 表示全部清除
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        if older_than_days is None:
            cursor.execute("DELETE FROM factor_cache")
        else:
            from datetime import timedelta
            cutoff = (datetime.now() - timedelta(days=older_than_days)).isoformat()
            cursor.execute("DELETE FROM factor_cache WHERE updated_at < ?", (cutoff,))

        conn.commit()
        conn.close()

    def save_stock_meta(self, code: str, name: str,
                       industry: Optional[str] = None,
                       market: Optional[str] = None):
        """保存股票元数据

        Args:
            code: 股票代码
            name: 股票名称
            industry: 所属行业
            market: 所属市场
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO stock_meta
            (code, name, industry, market, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (code, name, industry, market, datetime.now().isoformat()))

        conn.commit()
        conn.close()

    def get_stock_meta(self, code: str) -> Optional[Dict[str, Any]]:
        """获取股票元数据

        Args:
            code: 股票代码

        Returns:
            股票元数据，如果不存在则返回 None
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT code, name, industry, market
            FROM stock_meta
            WHERE code = ?
        """, (code,))

        row = cursor.fetchone()
        conn.close()

        if row is None:
            return None

        return {
            "code": row[0],
            "name": row[1],
            "industry": row[2],
            "market": row[3]
        }

    def get_stats(self) -> Dict[str, Any]:
        """获取存储统计信息

        Returns:
            统计信息字典
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM results")
        result_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(DISTINCT date) FROM results")
        date_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM factor_cache")
        cache_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM stock_meta")
        stock_count = cursor.fetchone()[0]

        conn.close()

        return {
            "result_count": result_count,
            "date_count": date_count,
            "cache_count": cache_count,
            "stock_count": stock_count
        }