"""初始化数据库：建库（如不存在）并创建全部表。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pymysql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

from app.config import get_settings
from app.database import Base
import app.models  # noqa: F401 - 注册全部 ORM 模型后再建表


def main():
    settings = get_settings()
    url = make_url(settings.market_db_url)
    conn = pymysql.connect(
        host=url.host or "localhost",
        port=url.port or 3306,
        user=url.username,
        password=url.password,
        charset="utf8mb4",
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{url.database}` CHARACTER SET utf8mb4")
        conn.commit()
    finally:
        conn.close()
    engine = create_engine(settings.market_db_url)
    Base.metadata.create_all(bind=engine)
    print(f"数据库 {url.database} 已就绪，全部表已创建")


if __name__ == "__main__":
    main()
