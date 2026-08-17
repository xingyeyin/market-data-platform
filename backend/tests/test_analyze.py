from datetime import datetime, timedelta

from app.services.analyze_service import detect_anomalies, moving_average


class _P:
    def __init__(self, ts, price):
        self.ts = ts
        self.price = price


def _points(values):
    now = datetime.now()
    return [_P(now - timedelta(days=len(values) - i), v) for i, v in enumerate(values)]


def test_moving_average():
    pts = _points([1, 2, 3, 4, 5])
    ma = moving_average(pts, 3)
    assert ma == [1.0, 1.5, 2.0, 3.0, 4.0]


def test_moving_average_small():
    pts = _points([10, 20])
    assert moving_average(pts, 5) == [10.0, 15.0]


def test_anomaly_detection():
    values = [100] * 20 + [500] + [100] * 5
    anomalies = detect_anomalies(_points(values), z_threshold=3.0)
    assert len(anomalies) == 1
    assert anomalies[0]["price"] == 500


def test_anomaly_flat_series():
    assert detect_anomalies(_points([5] * 10), z_threshold=3.0) == []


def test_anomaly_too_short():
    assert detect_anomalies(_points([1, 2, 3]), z_threshold=3.0) == []
