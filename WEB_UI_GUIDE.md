# Web UI - 快速使用指南

## 概述

Flask 网页界面提供了一个便捷的方式来监控投资组合、执行交易，以及通过图形界面调整配置参数。

## 启动 Web 服务

```bash
# 进入项目目录
cd c:\Users\42097\VS_projects\polymarket_trader

# 启动 Flask 应用（默认监听 http://localhost:5000）
python web/app.py
```

输出示例：
```
2026-03-03 16:19:44 - web.app - INFO - Scheduler started
 * Running on http://0.0.0.0:5000
 * Press CTRL+C to quit
```

## 页面功能

### 📊 Dashboard（仪表板）

访问 `http://localhost:5000/` 查看主仪表板。

**显示内容**：
- **投资组合摘要**
  - 初始资本
  - 当前现金余额
  - 总投资组合价值
  - 总收益百分比

- **最近交易历史**
  - 成交市场
  - 交易额
  - 盈利/亏损
  - 时间戳

- **调度器状态**
  - 当前后台调度器是否运行
  - 上一次执行时间

### 🎛️ 控制按钮

仪表板顶部提供了以下操作链接：

| 按钮 | 功能 |
|------|------|
| **Run now** | 立即手动触发一次信号检查和交易执行 |
| **Start scheduler** | 启动后台自动调度器（默认每 30 分钟运行一次） |
| **Stop scheduler** | 停止后台自动调度器 |
| **Settings** | 进入设置页面修改配置参数 |
| **Refresh status** | 刷新页面后查看最新数据 |

### ⚙️ Settings（设置页面）

访问 `http://localhost:5000/settings` 修改配置参数。

**支持修改的参数**（所有大写的参数）：

#### 交易参数
- `INITIAL_PORTFOLIO_VALUE` - 初始资本（美元）
- `MIN_TRADE_SIZE` - 最小交易额
- `MAX_TRADE_SIZE` - 最大单笔交易额
- `MAX_POSITION_SIZE` - 最大头寸占比（如 0.2 表示 20%）
- `DEFAULT_LEVERAGE` - 默认杠杆

#### 风险管理
- `MAX_DAILY_LOSS_PERCENT` - 每日最大亏损百分比（如 5 表示 5%）
- `MAX_DATE_DRAWDOWN_PERCENT` - 最大回撤百分比
- `STOP_LOSS_PERCENT` - 止损百分比
- `TAKE_PROFIT_PERCENT` - 止盈百分比

#### 用户分析
- `MIN_WINNING_RATE` - 最小胜率（如 0.55 表示 55%）
- `TOP_USERS_COUNT` - 追踪的顶级用户数量

#### 调度器
- `SCHEDULER_INTERVAL_SECONDS` - 后台调度间隔（秒，默认 1800 = 30 分钟）

**修改流程**：
1. 输入新值
2. 点击 "Save" 提交表单
3. 页面显示成功消息
4. 修改立即保存到 `config/settings.py`
5. **重启 Web 服务以应用部分配置更改**（某些参数需要重新初始化）

### 📡 Status API

访问 `http://localhost:5000/status` 获取 JSON 格式的系统状态，便于编程集成或监控脚本。

返回格式：
```json
{
  "portfolio": {
    "initial_capital": 100000,
    "current_cash": 99949.90,
    "total_portfolio_value": 100000,
    "open_positions": 0,
    "total_trades": 0,
    "unrealized_pnl": 0,
    "total_return_percent": 0
  },
  "scheduler_running": true,
  "last_run": "2026-03-03 16:21:35"
}
```

## 后台调度器

### 工作原理

启动 Flask 应用时会自动启动后台线程调度器，每隔 `SCHEDULER_INTERVAL_SECONDS` 秒（默认 1800 秒 = 30 分钟）执行一次以下操作：

1. **生成交易信号** - 基于顶级用户、市场趋势等因素
2. **评估信号强度** - 根据配置参数筛选高质量信号
3. **自动执行交易** - 受风险管理限制，开立新头寸或平仓

### 手动控制

- **立即运行** - 点击 Dashboard 上的 "Run now" 按钮，编程方式则调用 `/run` 接口
- **启用/禁用** - 使用 "Start scheduler" / "Stop scheduler" 链接控制自动运行

## 工作流示例

### 场景 1：实时监控和手动操作

```
1. python web/app.py                    # 启动服务
2. 浏览器打开 http://localhost:5000     # 查看 Dashboard
3. 点击 "Run now"                       # 立即执行交易策略
4. 查看最近交易历史和投资组合变化
5. 如需修改参数，点击 "Settings"
   - 调整 MIN_WINNING_RATE 或 MAX_POSITION_SIZE
   - 提交保存
   - 重启 Web 服务使其生效
6. 点击 "Stop scheduler" 停止后台任务（如需调试）
```

### 场景 2：无人值守自动交易

```
1. python web/app.py                    # 启动服务
   （使用 nohup python web/app.py & 或系统服务让其后台运行）
2. Dashboard 显示调度器运行状态
3. 每 30 分钟自动执行一次交易流程
4. 随时可通过 Web 页面查看投资组合和最新执行情况
5. 通过 Settings 页面调整风险参数或交易策略
```

### 场景 3：与外部系统集成

```python
import requests

# 获取系统状态
response = requests.get("http://localhost:5000/status")
status = response.json()
print(f"Scheduler running: {status['scheduler_running']}")
print(f"Portfolio value: {status['portfolio']['total_portfolio_value']}")

# 手动触发一次交易
requests.get("http://localhost:5000/run")

# 启动调度器
requests.get("http://localhost:5000/scheduler/start")
```

## 常见问题

### Q: 修改了参数为什么没有生效？

**A**: 某些参数（如 `INITIAL_PORTFOLIO_VALUE`、`TOP_USERS_COUNT`）在 Web 应用启动时被缓存。修改后需要重启 Flask 应用：
```bash
# 停止：按 Ctrl+C
# 重启：python web/app.py
```

### Q: 为什么调度器没有以指定的间隔运行？

**A**: 确保 `SCHEDULER_INTERVAL_SECONDS` 在 `settings.py` 中设置正确（单位为秒）。修改后需重启 Flask 应用。

### Q: 如何在生产环境中运行 Web 服务？

**A**: 对于生产环境，建议使用 WSGI 服务器（如 `gunicorn` 或 `waitress`）而不是 Flask 内置服务器：

```bash
pip install gunicorn
gunicorn -w 1 -b 0.0.0.0:5000 web.app:app
```

### Q: 如何使用 HTTPS？

**A**: 配置 Nginx 或 Apache 作为反向代理，使用 SSL/TLS 证书。Flask 应用本身不建议直接暴露到互联网。

## 集成 crontab（Linux/macOS）

在生产环境中确保 Web 服务持续运行：

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每次启动时自动启动 Flask，如果进程意外停止）
@reboot cd /path/to/polymarket_trader && python web/app.py > logs/web.log 2>&1 &

# 或使用 systemd（推荐）
# 创建 /etc/systemd/system/polymarket-web.service
[Unit]
Description=Polymarket Trading Web UI
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/polymarket_trader
ExecStart=/usr/bin/python3 web/app.py
Restart=on-failure

[Install]
WantedBy=multi-user.target

# 启动服务
sudo systemctl start polymarket-web
sudo systemctl enable polymarket-web
```

## 日志查看

Web 应用日志输出到控制台，也会记录到项目的 `logs/` 目录中：

```bash
# 实时查看日志
tail -f logs/web.app.log

# 查看最近的错误
grep ERROR logs/web.app.log
```

## 安全提示

⚠️ **重要**：

- 修改 `app.secret_key` 为强随机值（生产环境）
- 不要在公网上直接暴露 Flask 应用，使用反向代理
- 限制 Web UI 的访问 IP
- 定期备份 SQLite 数据库文件 `data/polymarket_trader.db`
- 不要在网页中存储或显示真实的 API 密钥

---

**更多信息**：详见 [README.md](README.md) 和 [QUICKSTART.md](QUICKSTART.md)

