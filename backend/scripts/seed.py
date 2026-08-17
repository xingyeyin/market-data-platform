"""初始化数据源与演示标的，并生成 30 天确定性模拟历史数据（离线可用）。"""
import os
import random
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import CollectSource, MarketItem, PricePoint

DEMO_ITEMS = [
    # (source_code, name, code, market)
    ("steam", "AK-47 | 红线 (久经沙场)", "AK-47 | Redline (Field-Tested)", "CS2 饰品"),
    ("steam", "AWP | 二西莫夫 (久经沙场)", "AWP | Asiimov (Field-Tested)", "CS2 饰品"),
    ("steam", "M4A1-S | 暴怒野兽 (久经沙场)", "M4A1-S | Hyper Beast (Field-Tested)", "CS2 饰品"),
    ("steam", "沙漠之鹰 | 印花集 (略有磨损)", "Desert Eagle | Printstream (Minimal Wear)", "CS2 饰品"),
    ("steam", "格洛克18型 | 渐变之色 (崭新出厂)", "Glock-18 | Fade (Factory New)", "CS2 饰品"),
    ("fund", "易方达消费行业股票", "110022", "基金净值"),
    ("fund", "招商中证白酒指数A", "161725", "基金净值"),
    ("fund", "易方达蓝筹精选混合", "005827", "基金净值"),
]

SEED_PRICES = {
    "AK-47 | Redline (Field-Tested)": 330,
    "AWP | Asiimov (Field-Tested)": 1200,
    "M4A1-S | Hyper Beast (Field-Tested)": 320,
    "Desert Eagle | Printstream (Minimal Wear)": 1700,
    "Glock-18 | Fade (Factory New)": 2600,
    "110022": 3.4,
    "161725": 1.1,
    "005827": 2.6,
}


def main():
    db = SessionLocal()
    sources: dict[str, CollectSource] = {}
    for code, name in (("steam", "Steam 饰品行情"), ("fund", "公募基金净值")):
        source = db.scalar(select(CollectSource).where(CollectSource.code == code))
        if source is None:
            source = CollectSource(code=code, name=name, enabled=True)
            db.add(source)
            db.flush()
        sources[code] = source

    random.seed(20260817)
    for source_code, name, code, market in DEMO_ITEMS:
        source = sources[source_code]
        item = db.scalar(select(MarketItem).where(MarketItem.source_id == source.id, MarketItem.code == code))
        if item is None:
            item = MarketItem(source_id=source.id, name=name, code=code, market=market, enabled=True)
            db.add(item)
            db.flush()
        count = db.scalar(select(func.count(PricePoint.id)).where(PricePoint.item_id == item.id)) or 0
        if count == 0:
            base = SEED_PRICES[code]
            price = base
            for i in range(30, 0, -1):
                ts = datetime.now() - timedelta(days=i)
                drift = random.uniform(-0.025, 0.028)
                price = max(0.01, price * (1 + drift))
                db.add(
                    PricePoint(
                        item_id=item.id,
                        ts=ts,
                        price=round(price, 4),
                        change_pct=round(drift * 100, 3),
                        volume=random.randint(50, 500) if source_code == "steam" else None,
                    )
                )
            ts = datetime.now()
            db.add(
                PricePoint(
                    item_id=item.id,
                    ts=ts,
                    price=round(price, 4),
                    change_pct=round(random.uniform(-0.02, 0.02), 3),
                    volume=random.randint(50, 500) if source_code == "steam" else None,
                )
            )
    db.commit()
    print("演示数据初始化完成：2 个数据源，8 个标的，每个标的 31 条历史价格")


if __name__ == "__main__":
    main()
