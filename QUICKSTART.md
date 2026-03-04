# Polymarket Trading System - 快速开始指南

## 系统已创建完成！ ✓

完整的Polymarket交易机会识别和自动交易系统已成功创建。

## 项目位置

```
c:\Users\42097\VS_projects\polymarket_trader\
```

## 核心功能

### ✓ 用户分析与顶级交易者识别
- 分析用户的胜率、期望值、利润因子
- 按领域(Crypto、Politics、Sports等)查找高胜率用户
- 用户表现趋势分析（最近30天）
- 用户之间的相关性分析

### ✓ 自动跟单功能
- 自动跟踪顶级用户的交易信号
- 多用户信号融合
- 可配置的资金分配策略
- 跟单延迟和风险控制

### ✓ 模拟交易与资金管理
- 投资组合头寸跟踪
- 实时盈亏计算
- 交易佣金和滑点模拟
- 杠杆控制
- 头寸大小限制

### ✓ 风险管理系统
- 日亏损限制监控
- 最大回撤控制
- 止损/止盈计算
- 头寸风险评估
- 实时风险指标

### ✓ 交易信号生成
- 跟单信号（基于顶级用户）
- 市场共识信号（基于市场概率）
- 用户模式信号（基于个人表现）
- 信号强度评级系统
- 信号排名和过滤

### ✓ 自动交易执行
- 基于信号的自动头寸开立
- 批量信号执行
- 头寸平仓管理
- 执行统计和摘要

### ✓ 完整的回测框架
- 跟单策略回测
- 市场动量策略回测
- 自定义策略回测
- 参数网格搜索优化
- 关键性能指标计算

### ✓ 性能分析
- 夏普比率、最大回撤、利润因子
- 盈利/亏损分析
- 累积收益计算
- 策略对比

## 快速开始

### 1. 验证系统完整性

```bash
cd c:\Users\42097\VS_projects\polymarket_trader
python test_system.py
```

### 2. 查看系统状态

```bash
python main.py --action status
```

### 3. 分析顶级交易者

```bash
# 找到所有顶级交易者
python main.py --action analysis

# 找到特定领域的顶级交易者（如Crypto）
python main.py --action analysis --category crypto

# 指定查看数量
python main.py --action analysis --limit 20
```

### 4. 生成和执行交易信号

```bash
# 生成信号并执行交易
python main.py --action trade

# 使用自定义初始资本
python main.py --action trade --capital 500000
```

### 5. 运行回测

```bash
# 跟单策略回测
python main.py --action backtest --strategy copy_trading

# 市场动量策略回测
python main.py --action backtest --strategy momentum
```

### 6. 运行详细示例

```bash
# 运行所有示例
python examples.py

# 运行特定示例
python examples.py 1    # 找到顶级用户
python examples.py 2    # 跟单分析
python examples.py 3    # 投资组合管理
python examples.py 4    # 风险管理
python examples.py 5    # 交易信号
python examples.py 6    # 回测
python examples.py 7    # 交易执行
```

## 项目结构

```
polymarket_trader/
├── config/
│   ├── settings.py              # ⚙️ 全局配置参数
├── data/
│   ├── database.py              # 💾 SQLite数据库管理
├── models/
│   ├── user.py                  # 👤 User数据模型
│   ├── market.py                # 📊 Market数据模型
│   └── trade.py                 # 💰 Trade数据模型
├── api/
│   └── polymarket_api.py        # 🔌 API层和数据生成
├── analysis/
│   ├── user_analytics.py        # 📈 用户分析模块
│   └── strategy_analyzer.py     # 🎯 策略分析模块
├── trading/
│   ├── portfolio_manager.py     # 💼 投资组合管理
│   ├── risk_manager.py          # ⚠️ 风险管理
│   ├── signal_generator.py      # 🔔 信号生成
│   └── executor.py              # ⚡ 交易执行
├── backtest/
│   └── backtester.py            # 🧪 回测框架
├── utils/
│   ├── logger.py                # 📝 日志系统
│   └── helpers.py               # 🛠️ 辅助函数
├── main.py                      # 🎯 主程序
├── examples.py                  # 📚 详细示例
├── test_system.py               # ✓ 系统测试
└── README.md                    # 📖 完整文档
```

## 配置自定义

编辑 `config/settings.py` 来调整：

### 交易参数
```python
INITIAL_PORTFOLIO_VALUE = 100000      # 初始资本
MIN_TRADE_SIZE = 10                   # 最小交易额
MAX_TRADE_SIZE = 5000                 # 最大交易额
MAX_POSITION_SIZE = 0.2               # 最大头寸占比(20%)
```

### 风险管理
```python
MAX_DAILY_LOSS_PERCENT = 5            # 每日最大亏损%
MAX_DRAWDOWN_PERCENT = 10             # 最大回撤%
STOP_LOSS_PERCENT = 2                 # 止损%
TAKE_PROFIT_PERCENT = 5               # 止盈%
```

### 用户分析
```python
MIN_USER_HISTORY = 10                 # 用户最小交易数
MIN_WINNING_RATE = 0.55               # 最小胜率(55%)
TOP_USERS_COUNT = 50                  # 追踪用户数
```

## 数据库

系统使用SQLite数据库，位置：
```
data/polymarket_trader.db
```

包含以下表：
- `users` - 用户数据和统计
- `markets` - 市场信息

## Web 用户界面 (可选)

如果你安装了 `flask`，可以通过内置的Web界面方便地查看投资组合、交易记录
以及调整配置参数。

```bash
# 启动服务器（默认监听 localhost:5000）
python web/app.py
```

打开浏览器访问 `http://localhost:5000` 查看仪表板，
通过顶部链接进入“Settings”页面修改参数。

页面顶部还提供：
- **Run now** 按钮：立即执行一次信号检测/交易
- **Start/Stop scheduler** 链接：控制后台自动运行

服务器启动时会自动启动后台调度器，
每 `30` 分钟 (`1800` 秒) 执行一次信号检测并自动交易。
页面也会显示当前调度器状态和上次运行时间。
如需停止请点 “Stop scheduler”，或终止并重新运行脚本。

> ⚠️ 修改设置后需重启服务器使其生效。
- `trades` - 交易历史
- `positions` - 当前持仓
- `portfolio_history` - 投资组合历史
- `signals` - 交易信号
- `strategy_performance` - 策略性能

## 主要指标

系统计算和追踪：

| 指标 | 说明 |
|------|------|
| **Win Rate** | 盈利交易 / 总交易数 |
| **Expectancy** | 期望每笔交易的收益 |
| **Profit Factor** | 总胜利 / 总亏损 |
| **Sharpe Ratio** | 风险调整后收益 |
| **Max Drawdown** | 峰值到谷值最大下跌 |
| **ROI** | 投资回报率 |
| **Leverage** | 当前杠杆倍数 |

## 测试结果

最后一次运行的完整测试结果：

```
✓ PASS: Imports
✓ PASS: Database
✓ PASS: API
✓ PASS: User Analytics
✓ PASS: Portfolio Management
✓ PASS: Signal Generation
✓ PASS: Backtester

Results: 7/7 tests passed
✓ All systems operational!
```

示例回测结果：
```
Copy Trading Strategy Backtest:
- Initial Capital: $100,000
- Final Capital: $579,191.84
- Return: 479.19%
- Total Trades: 239
- Win Rate: 74.06%
```

## 关键特点

### ✓ 无外部依赖
- 仅使用Python标准库
- 可在任何地方直接运行
- 无需pip install

### ✓ 完整的模拟环境
- 生成真实的模拟市场数据
- 10个用户、15个市场、500笔交易
- 不同胜率和风险特征的交易者

### ✓ 可扩展架构
- 模块化设计
- 易于添加新的分析方法
- 支持自定义策略

### ✓ 完整的文档和示例
- 7个详细示例脚本
- 详细的代码注释
- 完整的API文档

## 后续步骤

1. **浏览代码** - 理解各个模块的功能
2. **运行示例** - 学习如何使用各个功能
3. **修改参数** - 在 `config/settings.py` 调整参数
4. **开发策略** - 在 `examples.py` 中创建自定义策略
5. **集成API** - 准备好时连接真实的Polymarket API

## 使用建议

### 用于开发
- 在项目中尝试不同的策略
- 使用回测框架验证想法
- 调整参数优化表现

### 用于学习
- 学习Python交易系统开发
- 理解风险管理和头寸管理
- 深入学习量化交易概念

### 用于研究
- 分析预测市场的用户行为
- 研究跟单策略的有效性
- 优化资金分配算法

## 故障排除

如果遇到问题：

1. **导入错误** - 确保在项目根目录运行
2. **数据库错误** - 删除 `data/polymarket_trader.db` 重新初始化
3. **日志查看** - 检查 `logs/` 目录了解详细信息
4. **运行错误** - 确保使用 Python 3.8+

## 联系和支持

详见 [README.md](README.md) 获取完整文档。

---

**系统创建时间**: 2026-03-03  
**版本**: 1.0  
**状态**: ✓ 完全可运行
