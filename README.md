# 行情数据采集分析平台 (Market Data Platform)

自动采集公开行情数据（Steam 饰品行情 / 公募基金净值）→ 清洗去重入库 MySQL → 定时增量更新 → 趋势/均线/异常分析 → 可视化看板与报表导出。

> 定位：一个完整的 **数据采集 → 存储 → 分析 → 可视化 → 报表** 闭环项目。
> 所有数据源均为公开接口，采集频率低、仅取少量演示标的，遵守数据源使用规范。

## 技术栈

- **采集端**：Python 3.11 + httpx（超时/重试/失败保护）+ APScheduler 定时任务
- **存储**：MySQL 8.0（SQLAlchemy 2.0 ORM，`(标的, 时间)` 唯一约束去重）
- **服务端**：FastAPI + Pydantic（REST API）
- **前端**：Vue 3 + Vite + ECharts + Axios
- **测试**：pytest（分析算法 / 采集解析 / API）

## 目录结构

```text
market-data-platform/
├─ backend/
│  ├─ app/
│  │  ├─ collectors/    # 数据源采集器（Steam / 基金净值，可扩展）
│  │  ├─ services/      # 采集编排 / 分析 / 报表
│  │  ├─ api/           # REST 接口（标的 / 价格 / 统计 / 报表）
│  │  ├─ scheduler.py   # APScheduler 定时采集
│  │  ├─ models.py      # 数据源 / 标的 / 价格点 / 采集日志
│  │  └─ main.py        # FastAPI 入口
│  ├─ scripts/          # init_db.py（建库建表） / seed.py（演示数据）
│  └─ tests/            # pytest 单元与接口测试
├─ frontend/
│  └─ src/              # Vue3 页面：看板 / 标的 / 走势 / 统计 / 报表
└─ README.md
```

## 快速开始（本地）

### 1. 初始化数据库与演示数据

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\init_db.py   # 自动创建 market_data 库与全部表
python scripts\seed.py      # 写入 2 个数据源 + 8 个标的 + 31 天模拟历史数据
```

> 数据库连接默认 `root / Admin,123 @ localhost:3306`，可在 `backend/.env` 中修改。

### 2. 启动后端

```powershell
uvicorn app.main:app --reload --port 8000
```

健康检查：`http://localhost:8000/api/health`，接口文档：`http://localhost:8000/docs`

### 3. 启动前端

```powershell
cd ..\frontend
npm install
npm run dev
```

打开 `http://localhost:5173`（已配置 `/api` 代理到 8000）。

### 4. 触发采集

- 前端「采集标的」页点击 **立即采集**；
- 或 `POST http://localhost:8000/api/collect?source=steam`；
- 或等待定时任务（Steam 每小时 / 基金每 12 小时自动增量采集，可在 `.env` 调整间隔）。

### 运行测试

```powershell
cd backend
pytest -q
```

## 核心设计

1. **采集器抽象**：`BaseCollector` 统一超时、3 次重试与失败保护；新数据源只需实现 `fetch(item)` 并注册到 `collectors/__init__.py`。
2. **去重入库**：`(item_id, ts)` 唯一约束 + 批量存在性检查，重复采集不会产生脏数据。
3. **定时增量**：APScheduler 按数据源分别调度；每次采集写 `collect_log`，前端可追踪任务结果。
4. **分析**：MA5/MA20 均线、7/30 日涨跌幅、波动率（收益率标准差）、3σ 异常检测。
5. **报表**：CSV（UTF-8 BOM）与 XLSX（openpyxl，多 Sheet + 汇总页）一键导出。

## 待扩展方向

- 更多数据源（汇率 / 期货 / 天气）与统一适配；
- 异常检测升级为 SARIMA / 机器学习模型；
- 接入消息队列与告警推送（邮件 / 微信）。
