import matplotlib.pyplot as plt

# ===============================
# 3. 回测函数   已选择策略，根据该策略给出的买卖信号计算出每天的资产总值变化
# ===============================
def backtest(df, initial_cash=10000,buy_rate=0.2,sell_rate=0.1): #测多少日期由df数据决定
    #输入：这里df是get_data（源数据）经过某策略函数计算后新增买卖信号后的数据；初始资金；买卖比例
    #输出：源数据+买卖信号+每天的资产总值的df
    cash = initial_cash
    position = 0
    equity_curve = []  # 资金曲线

    for idx, row in df.iterrows():
        price = row['Close']
        signal = row['Position']

        # 买入

        if signal == 1:
            shares = cash / price * buy_rate
            cash -= shares * price
            position += shares    #仓位

        # 卖出
        elif signal == -1 and position > 0:
            cash += position*sell_rate * price
            position = (1-sell_rate)*position

        # 每日资产总值
        total_equity = cash + position * price
        equity_curve.append(total_equity)

    df['Equity'] = equity_curve
    return df


# ===============================
# 4. 性能指标计算
# ===============================
def performance_stats(df, initial_cash=10000):
    #输入：源数据+买卖信号+每天的资产总值（经过每天策略操作后的）的df；初始资金
    #输出：总收益；年化收益；最大回撤

    final_value = df['Equity'].iloc[-1]
    total_return = final_value / initial_cash - 1

    # 年化收益
    days = len(df)
    annual_return = (1 + total_return) ** (252 / days) - 1

    # 最大回撤
    cummax = df['Equity'].cummax()
    drawdown = (df['Equity'] - cummax) / cummax
    max_drawdown = drawdown.min()

    print("====== Performance ======")
    print(f"Final Equity: ${final_value:,.2f}")
    print(f"Total Return: {total_return * 100:.2f}%")
    print(f"Annualized Return: {annual_return * 100:.2f}%")
    print(f"Max Drawdown: {max_drawdown * 100:.2f}%")

    return total_return, annual_return, max_drawdown


# ===============================
# 5. 绘图函数
# ===============================
def plot_results(df, ticker,strategy):
    #输入：源数据+买卖信号+每天的资产总值的df
    #输出：每天资产变化的折线图
    plt.figure(figsize=(12, 6))
    plt.plot(df['Equity'], label='Equity Curve', color='green')
    plt.title(f"{ticker} - Equity Curve ({strategy} Strategy)")
    plt.xlabel("Date")
    plt.ylabel("Portfolio Value ($)")
    plt.legend()
    plt.grid(True)
    plt.show()