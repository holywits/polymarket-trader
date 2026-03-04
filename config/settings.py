"""
Configuration settings for Polymarket trader
"""
import os
from pathlib import Path
from datetime import timedelta

# Project root
PROJECT_ROOT = Path(__file__).parent.parent

# Database
DB_PATH = PROJECT_ROOT / "data" / "polymarket_trader.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# Logging
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_LEVEL = "INFO"

# Trading
INITIAL_PORTFOLIO_VALUE = 100000  # 初始模拟资金 $100,000
MIN_TRADE_SIZE = 10  # 最小交易额
MAX_TRADE_SIZE = 5000  # 最大单笔交易额
MAX_POSITION_SIZE = 0.2  # 最大头寸占比 (20%)
DEFAULT_LEVERAGE = 1.0  # 默认杠杆

# Risk Management
MAX_DAILY_LOSS_PERCENT = 5  # 每日最大亏损百分比
MAX_DATE_DRAWDOWN_PERCENT = 10  # 最大回撤
STOP_LOSS_PERCENT = 2  # 止损百分比
TAKE_PROFIT_PERCENT = 5  # 止盈百分比

# User Analytics
MIN_WINNING_RATE = 0.55  # 最小胜率 (55%)
TOP_USERS_COUNT = 50

# Copy Trading
COPY_WEIGHT = 0.8  # 跟单权重占比
PORTFOLIO_WEIGHT = 0.2  # 自有组合权重占比
COPY_DELAY = timedelta(minutes=5)  # 跟单延迟时间

# Market
CATEGORIES = [
    "politics",
    "sports",
    "crypto",
    "economics",
    "science",
    "entertainment",
    "other"
]

VOLUME_THRESHOLD = 1000  # 最小交易量
LIQUIDITY_THRESHOLD = 0.01  # 最小流动性

# Backtest
BACKTEST_INITIAL_CAPITAL = 100000
BACKTEST_COMMISSION = 0.002  # 0.2% 交易费用
BACKTEST_SLIPPAGE = 0.001  # 0.1% 滑点

# API
API_CACHE_DURATION = 300  # 数据缓存时长 (秒)
API_RATE_LIMIT = 100  # 每分钟API调用次数
API_TIMEOUT = 30  # 请求超时

# Data
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Simulation
USE_REAL_API = False  # 是否使用真实API
SIMULATION_MODE = True  # 模拟模式
SIMULATION_DATA_FILE = DATA_DIR / "simulation_data.json"
