# Polymarket Trading System

完整的Polymarket交易机会识别和自动交易系统

## 功能特性

### 1. 用户分析与跟单
- ✅ 找到不同领域高胜率的用户
- ✅ 用户胜率/期望值/利润因子计算
- ✅ 用户最近30天表现趋势分析
- ✅ 按分类查找领行交易者
- ✅ 用户之间的相关性分析

### 2. 自动跟单
- ✅ 跟踪顶级交易者的交易信号
- ✅ 自动复制用户的交易决策
- ✅ 可配置的资金分配权重
- ✅ 多用户信号聚合和融合

### 3. 模拟交易和资金管理
- ✅ 模拟投资组合管理
- ✅ 持仓跟踪和实时PnL计算
- ✅ 杠杆和头寸规模限制
- ✅ 交易佣金和滑点模拟
- ✅ 交易历史记录

### 4. 风险管理
- ✅ 日亏损限制检查
- ✅ 最大回撤监控
- ✅ 止损和止盈计算
- ✅ 头寸大小限制
- ✅ 风险指标实时监控

### 5. 交易信号生成
- ✅ 跟单信号（基于顶级用户）
- ✅ 市场共识信号（基于市场概率）
- ✅ 用户模式信号（基于个人表现）
- ✅ 信号强度评级（弱/中等/强/非常强）
- ✅ 信号排名和过滤

### 6. 自动交易执行
- ✅ 基于信号的自动头寸开立
- ✅ 受风险限制的头寸管理
- ✅ 批量信号执行
- ✅ 头寸平仓管理
- ✅ 执行摘要和统计

### 7. 策略回测框架
- ✅ 跟单策略回测
- ✅ 市场动量策略回测
- ✅ 自定义策略回测
- ✅ 参数网格搜索优化
- ✅ 性能指标计算

### 8. 性能分析
- ✅ 夏普比率计算
- ✅ 最大回撤分析
- ✅ 利润因子统计
- ✅ 盈利因子计算
- ✅ 累积收益和回报率

## 项目结构

```
polymarket_trader/
├── config/                  # 配置
│   ├── __init__.py
│   └── settings.py         # 全局配置参数
├── data/                    # 数据和数据库
│   ├── __init__.py
│   └── database.py         # SQLite数据库管理
├── models/                  # 数据模型
│   ├── __init__.py
│   ├── user.py            # User数据模型
│   ├── market.py          # Market数据模型
│   └── trade.py           # Trade数据模型
├── api/                     # API层（模拟）
│   ├── __init__.py
│   └── polymarket_api.py   # 数据生成和API
├── analysis/                # 分析模块
│   ├── __init__.py
│   ├── user_analytics.py    # 用户分析
│   └── strategy_analyzer.py # 策略分析
├── trading/                 # 交易引擎
│   ├── __init__.py
│   ├── portfolio_manager.py # 投资组合管理
│   ├── risk_manager.py      # 风险管理
│   ├── signal_generator.py  # 信号生成
│   └── executor.py          # 交易执行
├── backtest/                # 回测框架
│   ├── __init__.py
│   └── backtester.py       # 回测引擎
├── utils/                   # 工具函数
│   ├── __init__.py
│   ├── logger.py           # 日志
│   └── helpers.py          # 辅助函数
├── main.py                 # 主程序
├── examples.py             # 使用示例
├── requirements.txt        # 依赖（含 Flask 可选，用于Web UI）
└── README.md              # 文档
```

## 快速开始

### 1. 安装和运行

```bash
# 无需安装，直接运行（Python 3.8+）
python main.py --action analysis
```

### 2. 命令行选项

```bash
# 显示系统状态
python main.py --action status

# 分析顶级交易者
python main.py --action analysis --limit 20

# 在特定领域寻找交易者
python main.py --action analysis --category crypto

# 执行交易策略
python main.py --action trade

# 运行回测
python main.py --action backtest --strategy copy_trading
python main.py --action backtest --strategy momentum

# 使用自定义初始资本
python main.py --capital 500000
```

### 3. Web 用户界面 (可选)

安装 Flask 后可启动轻量级界面查看系统运行状态和编辑配置。

```bash
pip install flask  # 如果尚未安装
python web/app.py     # 启动Web服务
```

访问 `http://localhost:5000`：
- **Dashboard** – 当前投资组合摘要与最近几笔交易
  - 页面显示调度器当前运行状态和上次执行时间
  - 提供 “Run now” 按钮立即触发一次交易
  - 可以通过 “Start/Stop scheduler” 控制后台循环
- **Settings** – 编辑 `settings.py` 中的参数

服务器内置调度器会每 30 分钟运行一次策略（默认 1800 秒）。
当然也可以手动运行或者重新启动应用来重置周期。

### 4. 运行示例

```bash
# 运行所有示例
python examples.py

# 运行特定示例
python examples.py 1  # 找到顶级用户
python examples.py 2  # 跟单分析
python examples.py 3  # 投资组合管理
python examples.py 4  # 风险管理
python examples.py 5  # 交易信号
python examples.py 6  # 回测
python examples.py 7  # 交易执行
```

## 核心功能使用

### Example 1: 找到高胜率用户

```python
from api.polymarket_api import get_api
from analysis.user_analytics import UserAnalytics

api = get_api()
analytics = UserAnalytics(api)

# 找到顶级用户
top_users = analytics.find_top_users(
    limit=50,
    min_win_rate=0.55,
    category='crypto'
)

for user in top_users[:10]:
    print(f"{user['user_name']}: {user['win_rate']:.2%}")
```

### Example 2: 自动跟单

```python
from trading.signal_generator import SignalGenerator, SignalStrength
from trading.executor import TradeExecutor
from trading.portfolio_manager import PortfolioManager
from trading.risk_manager import RiskManager

# 初始化系统
portfolio = PortfolioManager(initial_capital=100000)
risk_manager = RiskManager(portfolio)
signal_gen = SignalGenerator()
executor = TradeExecutor(portfolio, risk_manager)

# 生成信号
signals = signal_gen.generate_all_signals()
strong_signals = signal_gen.filter_signals_by_strength(signals, SignalStrength.STRONG)

# 执行交易
executor.execute_multiple_signals(strong_signals, max_positions=5)
```

### Example 3: 策略回测

```python
from backtest.backtester import Backtester

backtester = Backtester()

# 运行跟单策略回测
results = backtester.run_copy_trading_backtest(
    top_users_limit=20,
    min_win_rate=0.55,
    initial_capital=100000
)

# 显示结果
backtester.print_backtest_summary()
```

### Example 4: 分析用户趋势

```python
from analysis.user_analytics import UserAnalytics

analytics = UserAnalytics()

# 获取用户最近30天表现
trend = analytics.get_user_trend(user_id, days=30)

print(f"最近胜率: {trend['recent_win_rate']:.2%}")
print(f"最近P&L: ${trend['recent_profit_loss']:,.0f}")
print(f"趋势: {trend['trend']}")
```

## 数据库

系统使用SQLite数据库存储：
- 用户信息和性能数据
- 市场数据
- 交易历史
- 投资组合持仓
- 交易信号
- 策略性能

数据库文件：`data/polymarket_trader.db`

## 配置

编辑 `config/settings.py` 来自定义：

```python
# 交易参数
INITIAL_PORTFOLIO_VALUE = 100000
MIN_TRADE_SIZE = 10
MAX_TRADE_SIZE = 5000
MAX_POSITION_SIZE = 0.2  # 20%

# 风险管理
MAX_DAILY_LOSS_PERCENT = 5
MAX_DRAWDOWN_PERCENT = 10
STOP_LOSS_PERCENT = 2
TAKE_PROFIT_PERCENT = 5

# 用户分析
MIN_USER_HISTORY = 10
MIN_WINNING_RATE = 0.55  # 55%
TOP_USERS_COUNT = 50

# 回测
BACKTEST_COMMISSION = 0.002
BACKTEST_SLIPPAGE = 0.001
```

## 性能指标

系统计算以下关键指标：

- **胜率**: 盈利交易 / 总交易数
- **期望值**: (胜率 × 平均胜利) + ((1 - 胜率) × 平均亏损)
- **利润因子**: -平均胜利 / 平均亏损
- **夏普比率**: (平均回报 - 无风险率) / 标准差
- **最大回撤**: 从峰值到谷值的最大下跌
- **收益率**: (最终资产 - 初始资产) / 初始资产

## 日志

日志文件保存在 `logs/` 目录：
- `main.log`: 主程序日志
- `analysis_.log`: 分析模块日志
- `trading_.log`: 交易模块日志
- 等等

## 无外部依赖

该项目仅使用Python标准库：
- sqlite3: 数据库
- json: 数据序列化
- datetime: 时间处理
- random: 随机数
- logging: 日志记录
- typing: 类型提示
- 等等

## 未来改进

- [ ] 连接真实API（Polymarket CLOB API）
- [ ] 机器学习预测模型
- [ ] Web界面/仪表板
- [ ] 实时市场数据推送
- [ ] 高级交易策略
- [ ] 并行回测
- [ ] 数据可视化
- [ ] 邮件/Telegram通知

## 注意事项

- 这是一个教育示例系统，使用模拟数据
- 实际投资前，请进行充分的回测和风险评估
- 所有交易策略均应在真实资金前充分测试
- 过往表现不代表未来结果

## 许可证

MIT

## 联系

如有问题，请参考代码注释或创建Issue。
