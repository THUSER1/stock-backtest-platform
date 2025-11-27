import pandas as pd
from src.backtest import backtest, performance_stats, plot_results
from src.get_data import get_data
def bollinger_generate_signals(df, period=20, num_std=2):
    """
    Bollinger Bands (布林带) 反转策略
    参数:
        period: 计算均线与标准差的周期长度（默认20）
        num_std: 上下轨标准差倍数（默认2）
    """
    #输入：get_data的获取数据，另外两个如上
    #输出：dataframe数据，新增每日买卖信号列

    df = df.copy()

    #  计算布林带三条线
    df['MA'] = df['Close'].rolling(window=period).mean()
    df['STD'] = df['Close'].rolling(window=period).std()
    df['Upper'] = df['MA'] + num_std * df['STD']
    df['Lower'] = df['MA'] - num_std * df['STD']

    #  初始化信号
    df['Signal'] = 0
    df.loc[df['Close'] < df['Lower'], 'Signal'] = 1   # 买入信号（超卖）
    df.loc[df['Close'] > df['Upper'], 'Signal'] = -1  # 卖出信号（超买）

    #  移动信号一行，防止“未来数据泄露”
    df['Position'] = df['Signal'].shift(1)

    return df

if __name__ == "__main__":
    ticker = "UAMY"
    data = get_data(ticker, "2025-01-01", "2025-10-13")
    data = bollinger_generate_signals(data)
    result = backtest(data)
    performance_stats(result)
    plot_results(result, ticker,"Bollinger")