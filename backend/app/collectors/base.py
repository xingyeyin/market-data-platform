import logging
import time

import httpx

logger = logging.getLogger(__name__)


class BaseCollector:
    """采集器基类：统一超时、重试、失败保护。"""

    name = "base"
    timeout = 15
    retries = 3

    def __init__(self, timeout: int = 15):
        self.timeout = timeout

    def _get_json(self, url: str, params: dict | None = None, headers: dict | None = None) -> dict | None:
        last_err: Exception | None = None
        for attempt in range(1, self.retries + 1):
            try:
                resp = httpx.get(url, params=params, headers=headers, timeout=self.timeout, follow_redirects=True)
                resp.raise_for_status()
                return resp.json()
            except Exception as exc:  # noqa: BLE001 - 采集器需要兜底
                last_err = exc
                logger.warning("%s 采集失败(第%s次): %s", self.name, attempt, exc)
                if attempt < self.retries:
                    time.sleep(attempt * 1.5)
        raise RuntimeError(f"{self.name} 请求失败: {last_err}")

    def fetch(self, item) -> dict | None:
        """子类实现：返回规范化后的原始结果；失败返回 None 由上层跳过。"""
        raise NotImplementedError
