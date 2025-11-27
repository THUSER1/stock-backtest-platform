from src.factor_selection import rank_stocks
from src.ma_strategy import ma_generate_signals
from src.bollinger_strategy import bollinger_generate_signals
from src.rsi_strategy import rsi_generate_signals
from src.backtest import backtest, performance_stats
from src.get_data import get_data
from scipy.stats import spearmanr


#长期因子计算的数据来源默认是近三个月的，因此用户选择日期有限
#短期因子计算的数据来源由用户start-end决定
#长期因子回测数据为start-current，尽可能的长
#短期因子(或不可持有)回测数据为end-current，不用过去的数据进行回测同时给用户自行决定的空间
def analyze_stocks(tickers, start, end, current, short_window=7, long_window=30,
                   buy_rate=0.2, sell_rate=0.1):
    """完整分析流程"""
#输入：short/long window仅供ma策略使用，另外两个策略的window在这不可设置
    # 1. 因子评分
    print("正在计算因子评分...")
    scores_df = rank_stocks(tickers, start, end)
    #scores_df包含股票名，短期，长期因子的数据，每个因子的评分，长期、短期、总得分,且已经排好序
    results = []

    # 2. 对每个股票回测
    for ticker in tickers:
        print(f"正在回测 {ticker}...")

        try:
            # 判断类别
            stock_scores = scores_df[scores_df['Ticker'] == ticker].iloc[0]
            is_long = (stock_scores['LongScore'] > 5) or (stock_scores['LongScore'] < 5 and stock_scores['ShortScore'] < 5)

            # 根据类别选择回测数据
            if is_long:
                # 长期或不持有：从开始时间到当前时间
                backtest_data = get_data(ticker, start, current)
            else:
                # 短期：从结束时间到当前时间
                backtest_data = get_data(ticker, end, current)

            if len(backtest_data) < 12:
                print(f"⚠️ {ticker} 回测数据不足")
                continue

            # 回测四个策略（正MA、反MA、布林带、RSI）
            strategies_results = []

            # 正MA策略
            ma_data = ma_generate_signals(backtest_data.copy(), short_window, long_window,0)
            ma_result = backtest(ma_data, buy_rate=buy_rate, sell_rate=sell_rate)
            ma_stats = performance_stats(ma_result)
            strategies_results.append({
                'name': 'MA',
                'return': ma_stats[0],
                'annual_return': ma_stats[1],
                'max_drawdown': ma_stats[2]
            })

            # 反MA策略
            cma_data = ma_generate_signals(backtest_data.copy(), short_window, long_window,1)
            cma_result = backtest(cma_data, buy_rate=buy_rate, sell_rate=sell_rate)
            cma_stats = performance_stats(cma_result)
            strategies_results.append({
                'name': 'Counter MA',
                'return': cma_stats[0],
                'annual_return': cma_stats[1],
                'max_drawdown': cma_stats[2]
            })

            # 布林带策略
            bb_data = bollinger_generate_signals(backtest_data.copy())
            bb_result = backtest(bb_data, buy_rate=buy_rate, sell_rate=sell_rate)
            bb_stats = performance_stats(bb_result)
            strategies_results.append({
                'name': 'Bollinger',
                'return': bb_stats[0],
                'annual_return': bb_stats[1],
                'max_drawdown': bb_stats[2]
            })

            # RSI策略
            rsi_data = rsi_generate_signals(backtest_data.copy())
            rsi_result = backtest(rsi_data, buy_rate=buy_rate, sell_rate=sell_rate)
            rsi_stats = performance_stats(rsi_result)
            strategies_results.append({
                'name': 'RSI',
                'return': rsi_stats[0],
                'annual_return': rsi_stats[1],
                'max_drawdown': rsi_stats[2]
            })

            # 找最优策略:回报率最高的
            best_strategy = max(strategies_results, key=lambda x: x['return'])


            results.append({
                'ticker': ticker,
                'long_score': stock_scores['LongScore'],
                'short_score': stock_scores['ShortScore'],
                'best_strategy': best_strategy
            })

        except Exception as e:
            print(f"回测 {ticker} 失败: {e}")
            continue

    # 3. 分类  找出短期/长期/不推荐持有的股票
    long_term = [r for r in results if r['long_score'] > 5]
    short_term = [r for r in results if r['short_score'] > 5 ]
    not_hold = [r for r in results if r['long_score'] <= 5 and r['short_score'] <= 5]

    return {
        'long_term': long_term,
        'short_term': short_term,
        'not_hold': not_hold
    }



if __name__ == "__main__":
   # 第一个函数测试配置
    test_tickers = ["AAPL","UAMY","MSFT","VOR","CRML","NVDA"]
    #test_tickers = ["AAPL"]
    test_start = "2025-03-01"
    test_end = "2025-10-01"
    test_current = "2025-11-01"

    print("开始测试 analyze_stocks 函数...")
    print(f"测试股票: {test_tickers}")
    print(f"测试期间: {test_start} 至 {test_end}")
    print("=" * 60)

    # 运行测试
    results = analyze_stocks(
        tickers=test_tickers,
        start=test_start,
        end=test_end,
        current=test_current,
        short_window=7,
        long_window=15,
        buy_rate=0.2,
        sell_rate=0.1
    )

    # 打印结果
    print("\n" + "=" * 60)
    print("测试结果:")
    print("=" * 60)

    print("\n✅ 适合长期持有:")
    for r in results['long_term']:
        print(f"  {r['ticker']} - 评分: {r['long_score']:.2f}")
        print(f"    最优策略: {r['best_strategy']['name']}")
        print(f"    收益率: {r['best_strategy']['return'] * 100:.2f}%")

    print("\n⚡ 适合短期持有:")
    for r in results['short_term']:
        print(f"  {r['ticker']} - 评分: {r['short_score']:.2f}")
        print(f"    最优策略: {r['best_strategy']['name']}")
        print(f"    收益率: {r['best_strategy']['return'] * 100:.2f}%")

    print("\n❌ 不适合持有:")
    for r in results['not_hold']:
        print(f"  {r['ticker']} - 长期: {r['long_score']:.2f}, 短期: {r['short_score']:.2f}")
        print(f"    最优策略: {r['best_strategy']['name']}")
        print(f"    收益率: {r['best_strategy']['return'] * 100:.2f}%")
    print("\n测试完成！")


#第二个函数测试配置
    # test_tickers = [
    #     "AAPL", "UAMY", "GOOGL", "AMZN", "META", "NVDA", "TSLA",
    #     "MSFT", "BAC", "WFC", "KO", "PEP", "WMT", "JNJ", "PFE",
    #     "BA", "CAT", "XOM", "CVX", "DIS", "V", "MA", "NFLX",
    #     "INTC", "AMD", "QCOM", "COST", "HD", "SBUX", "MCD",
    #     "F", "GM", "UBER", "DAL", "AAL", "PYPL", "SQ",
    #     "NKE", "LULU", "TGT", "BABA", "JD", "PDD", "SHOP",
    #     "ZM", "DOCU", "SNOW", "ROKU", "PINS", "SNAP", "TWTR"
    # ]
    #
    # # 运行相关性验证
    # correlation, valid_count = validate_correlation(
    #     tickers=test_tickers[:30],  # 测试前50只
    #     start="2025-01-01",
    #     end="2025-10-14",
    #     short_window=7,
    #     long_window=90,
    #     buy_rate=0.2,
    #     sell_rate=0.1
    # )
    #
    # if correlation is not None:
    #     print(f"\n🎯 最终结果: {valid_count}只有效股票, 排名相关系数={correlation:.4f}")