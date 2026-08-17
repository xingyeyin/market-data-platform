import json

from app.collectors.steam import SteamCollector, parse_cny_price


def test_parse_cny_price():
    assert parse_cny_price("¥ 12.34") == 12.34
    assert parse_cny_price("¥12,345.67") == 12345.67
    assert parse_cny_price("") is None
    assert parse_cny_price(None) is None


def test_steam_fetch(monkeypatch):
    collector = SteamCollector(timeout=5)

    def fake_get(url, params=None, headers=None, timeout=None, follow_redirects=None):
        class R:
            def raise_for_status(self):
                pass

            def json(self):
                return {"success": True, "lowest_price": "¥ 66.66", "median_price": "¥ 70.00", "volume": "123"}

        return R()

    monkeypatch.setattr("httpx.get", fake_get)
    result = collector.fetch(type("Item", (), {"code": "AK-47 | Redline (Field-Tested)"})())
    assert result["price"] == 66.66
    assert result["volume"] == 123


def test_steam_fetch_failure(monkeypatch):
    collector = SteamCollector(timeout=5)

    def fake_get(url, params=None, headers=None, timeout=None, follow_redirects=None):
        class R:
            def raise_for_status(self):
                pass

            def json(self):
                return {"success": False}

        return R()

    monkeypatch.setattr("httpx.get", fake_get)
    assert collector.fetch(type("Item", (), {"code": "x"})()) is None
