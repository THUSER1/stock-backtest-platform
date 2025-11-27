import pandas as pd
import numpy as np
from src.backtest import backtest, performance_stats, plot_results
from src.get_data import get_data

def rsi_generate_signals(df, rsi_period=14, upper=70, lower=30):
    """
    RSI 策略逻辑（单函数版本）：
    - 计算 RSI 指标
    - RSI < lower → 买入信号（超卖）
    - RSI > upper → 卖出信号（超买）
    """
    #输入：get_data的获取数据，计算rsi的平均涨跌幅的滑动窗口以及上下界
    #输出：dataframe数据，新增每日买卖信号列

    df = df.copy()

    # ===== 1. 计算 RSI =====
    delta = df['Close'].diff()  # 计算相邻价格变化

    # 分离涨跌
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    # 用滚动窗口计算平均涨幅和跌幅
    avg_gain = gain.rolling(window=rsi_period, min_periods=rsi_period).mean()
    avg_loss = loss.rolling(window=rsi_period, min_periods=rsi_period).mean()

    # 计算 RSI
    rs = avg_gain / avg_loss
    df['RSI'] = 100 - (100 / (1 + rs))

    # ===== 2. 生成交易信号 =====
    df['Signal'] = 0
    df.loc[df['RSI'] < lower, 'Signal'] = 1    # 超卖 → 买入
    df.loc[df['RSI'] > upper, 'Signal'] = -1   # 超买 → 卖出

    # ===== 3. 防止未来数据泄漏 =====
    df['Position'] = df['Signal'].shift(1)

    return df
if __name__ == "__main__":
    ticker = "UAMY"
    #data = get_data(ticker,"2024-09-01","2025-10-01")
    data = get_data(ticker, "2025-01-01", "2025-10-13")
    data = rsi_generate_signals(data)
    result = backtest(data)
    performance_stats(result)
    plot_results(result, ticker,"RSI")