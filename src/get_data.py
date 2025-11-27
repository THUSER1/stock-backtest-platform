import yfinance as yf
import pandas as pd

# 获取数据函数
def get_data(ticker="AAPL", start="2022-01-01", end="2023-05-01"):
    #输入：股票名，起止日期
    #输出：该股票在这一段日期内每天的开盘价，收盘价，最高价，最低价和交易量
    df = yf.download(ticker, start=start, end=end)
    df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df

if __name__ == "__main__":
    data = get_data("VOR", start="2015-9-30", end="2025-10-09")
    print(data.head())
