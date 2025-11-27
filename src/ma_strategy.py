import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

from src.backtest import backtest, performance_stats, plot_results
from src.get_data import get_data

allow_fractional = True  # True 表示允许小数股

# 生成均线信号

def ma_generate_signals(df, short_window=5, long_window=20,reverse=0):
    #输入：get_data的获取数据，长期和短期的滑动窗口（用于计算均价），是否为反ma
    #输出：dataframe数据，新增每日买卖信号列

    df['MA_short'] = df['Close'].rolling(window=short_window).mean()
    df['MA_long'] = df['Close'].rolling(window=long_window).mean()

    # 信号：1=买入，-1=卖出，0=空仓
    df['Signal'] = 0
    if reverse == 0:
        df.loc[df['MA_short'] > df['MA_long'], 'Signal'] = 1      #1时为正ma
        df.loc[df['MA_short'] < df['MA_long'], 'Signal'] = -1
    else:
        df.loc[df['MA_short'] > df['MA_long'], 'Signal'] = -1      #-1时为反ma
        df.loc[df['MA_short'] < df['MA_long'], 'Signal'] = 1
    # position：前一日信号决定当日持仓
    df['Position'] = df['Signal'].shift(1)
    df = df.dropna()   #去除NA
    return df


# ===============================
# 6. 主程序
# ===============================
if __name__ == "__main__":
    ticker = "UAMY"
    #data = get_data(ticker,"2024-09-01","2025-10-01")
    data = get_data(ticker, "2025-01-01", "2025-10-13")
    data = ma_generate_signals(data,reverse=1)
    result = backtest(data)
    performance_stats(result)
    plot_results(result, ticker,"MA")
