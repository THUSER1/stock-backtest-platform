import yfinance as yf
import pandas as pd
import numpy as np
#from sklearn.preprocessing import MinMaxScaler
from src.get_data import get_data

# ============================================================================
# 配置区
# ============================================================================

# 时间窗口
SHORT_WINDOW = 7  # 短期指标的天数
LONG_WINDOW=90
# 评分阈值配置
SCORE_THRESHOLDS = {
    'volatility': {'bins': [0.015, 0.025, 0.035, 0.045, 0.06], 'scores': [10, 8, 6, 4, 2, 0], 'higher_better': False},
    'pe': {'bins': [10, 20, 30, 40, 50], 'scores': [10, 8, 6, 4, 2, 1], 'higher_better': False},
    'revenue_growth': {'bins': [0.02, 0.05, 0.1, 0.15, 0.2], 'scores': [1, 3, 5, 7, 9, 10], 'higher_better': True},
    'net_margin': {'bins': [0.09, 0.18, 0.3, 0.4, 0.5], 'scores': [1, 3, 5, 7, 9, 10], 'higher_better': True},
    'fcf_margin': {'bins': [0.05, 0.16, 0.27, 0.39, 0.5], 'scores': [1, 3, 5, 7, 9, 10], 'higher_better': True},
    'momentum': {'bins': [0, 0.05, 0.15, 0.25, 0.35], 'scores': [1, 3, 4, 7, 9, 10], 'higher_better': True},
    'volatility_temp': {'bins': [0.01, 0.03, 0.08, 0.15, 0.25], 'scores': [1, 3, 5, 7, 9, 10], 'higher_better': False},
    'rsi': {'bins': [70, 65, 60, 55, 45], 'scores': [1, 3, 5, 7, 9, 10], 'higher_better': False},
    'volume_ratio': {'bins': [1.0, 1.5, 2.2, 3, 4], 'scores': [1, 3, 5, 7, 9, 10], 'higher_better': True},
}

# 权重配置
LONG_TERM_WEIGHTS = {
    'volatility': 0.10,
    'pe': 0.15,
    'revenue_growth': 0.35,
    'fcf_margin': 0.20,
    'net_margin': 0.20
}

SHORT_TERM_WEIGHTS = {
    'momentum': 0.45,
    'volatility_temp': 0.10,
    'rsi': 0.20,
    'volume_ratio': 0.25
}

# 综合评分权重
LONG_TERM_WEIGHT = 0.6
SHORT_TERM_WEIGHT = 0.4


def get_last_value(series):   #获取某结果的最新数据
    """安全地获取Series的最后一个标量值"""
    if series is None or len(series) == 0:
        return np.nan
    last_val = series.iloc[-1]
    if isinstance(last_val, pd.Series):
        last_val = last_val.iloc[-1] if len(last_val) > 0 else np.nan
    return float(last_val) if not pd.isna(last_val) else np.nan



def compute_volatility(data,window=SHORT_WINDOW):
    """计算波动率（收益率标准差）"""
    #输入：data；天数
    #输出：最新的 回报率在一定天数间的波动率
    data['Return'] = data['Close'].pct_change()
    vol = data['Return'].rolling(window).std().iloc[-1]  # 近temp天波动率
    return vol

def calculate_momentum(data, window=SHORT_WINDOW):
    """计算动量（价格涨幅）"""
    #输入：data;天数
    #输出：动量：每一天的价格比上之前一段时间内平均价格
    if len(data['Close']) < window:
        return np.nan
    momentum = data['Close'] / data['Close'].rolling(window).mean() - 1
    return momentum

def calculate_rsi(data, window=SHORT_WINDOW):
    """计算RSI指标"""
    #输入：data;天数
    #输出：每一天的rsi
    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))   #和rs成正相关
    return rsi

def calculate_volatility(data, window=SHORT_WINDOW):
    """计算波动率"""
    #输入：data；天数
    #输出：每天的 回报率在一定天数间的波动率
    returns=data['Return']
    vol = returns.rolling(window).std()  #.iloc[-1]？
    return vol


def calculate_volume_ratio(data, window=SHORT_WINDOW):
    """计算成交量比率"""
    #输入：data；天数
    #输出：每天的成交量和之前一段时间平均成交量的比值，可看出是否成交量在增长
    volumes=data['Volume']
    avg_volume = volumes.rolling(window).mean()
    ratio = volumes / avg_volume
    return ratio

def calculate_return(data):
    #输入：data；天数
    #输出：每天相较上一天的回报变化率
    returns=data['Close'].pct_change()
    return returns
def get_factors(tickers, start="2025-07-01", end="2025-10-01"):
    #输入：股票名数组；起止日期
    #输出：返回一个df，包含股票名，短期，长期因子的数据

    results = []

    for t in tickers:
        try:
            #获取价格数据，财报数据
            tk = yf.Ticker(t)
            info = tk.info
            fin = tk.financials
            data = get_data(t,start,end)

            #计算短期因子
            data['Return'] = calculate_return(data)
            data['Momentum'] = calculate_momentum(data,window=SHORT_WINDOW)
            data['Volatility_temp'] = calculate_volatility(data, window=SHORT_WINDOW)
            data['Volume_Ratio'] = calculate_volume_ratio(data,window=SHORT_WINDOW)
            data['RSI'] = calculate_rsi(data, window=SHORT_WINDOW)

            # 获取最新值（确保是标量）
            momentum = get_last_value(data['Momentum'])
            volatility_temp = get_last_value(data['Volatility_temp'])
            volume_ratio = get_last_value(data['Volume_Ratio'])
            rsi = get_last_value(data['RSI'])

            # 计算长期因子
            long_vol_window = min(LONG_WINDOW, len(data))
            volatility_series = calculate_volatility(data, window=long_vol_window)   #这里是长期波动率，上面是短期
            volatility = get_last_value(volatility_series)

            pe = info.get('trailingPE', np.nan)
            revenue_growth = info.get('revenueGrowth', np.nan)
            net_income = fin.loc['Net Income'].iloc[0] if 'Net Income' in fin.index else np.nan

            free_cashflow = info.get('freeCashflow', np.nan)

            revenue = info.get('totalRevenue', np.nan)
            net_margin = net_income / revenue if revenue else np.nan
            fcf_margin = free_cashflow / revenue if revenue else np.nan



            results.append({
                'Ticker': t,

                #long term fators
                'Volatility': volatility,
                'PE': pe,
                'RevenueGrowth': revenue_growth,
                'NetIncome': net_margin,
                'FreeCashflow': fcf_margin,

                #short term factors
                'Momentum': momentum,
                'Volatility_temp': volatility_temp,
                'Volume_Ratio': volume_ratio,
                'RSI': rsi
            })
        except Exception as e:
            print(f"⚠️ Error fetching {t}: {e}")
            continue

    df = pd.DataFrame(results)
    return df

def score_factor(value, factor_name):
    """
    根据因子名称自动查找配置并打分
    参数:
        value: 因子值
        factor_name: 因子名称（必须在SCORE_THRESHOLDS中定义）
    返回:
        0-10分的评分
    """
    if pd.isna(value):
        return 0

    config = SCORE_THRESHOLDS[factor_name]
    bins = config['bins']
    scores = config['scores']

    # 根据阈值打分
    for i, threshold in enumerate(bins):
        if value < threshold:
            return scores[i]

    return scores[-1]    #exceed max value in bins


def add_scores(df):
    """
    为DataFrame添加所有因子的评分列
    参数:
        df: 包含原始因子的DataFrame
    返回:
        添加了评分列的DataFrame
    """
    #输入：包含股票名，短期，长期因子的数据
    #输出：返回一个df，包含股票名，短期，长期因子的数据，新增每个因子的评分列的df
    df = df.copy()
    # 长期因子打分
    df['Volatility_score'] = df['Volatility'].apply(lambda x: score_factor(x, 'volatility'))
    df['PE_score'] = df['PE'].apply(lambda x: score_factor(x, 'pe'))
    df['RevenueGrowth_score'] = df['RevenueGrowth'].apply(lambda x: score_factor(x, 'revenue_growth'))
    df['NetMargin_score'] = df['NetIncome'].apply(lambda x: score_factor(x, 'net_margin'))
    df['FCFMargin_score'] = df['FreeCashflow'].apply(lambda x: score_factor(x, 'fcf_margin'))

    # 短期因子打分
    df['Momentum_score'] = df['Momentum'].apply(lambda x: score_factor(x, 'momentum'))
    df['VolatilityTemp_score'] = df['Volatility_temp'].apply(lambda x: score_factor(x, 'volatility_temp'))
    df['VolumeRatio_score'] = df['Volume_Ratio'].apply(lambda x: score_factor(x, 'volume_ratio'))
    df['RSI_score'] = df['RSI'].apply(lambda x: score_factor(x, 'rsi'))

    return df


def calculate_composite_scores(df):
    """
    计算加权综合得分
    参数:
        df: 包含各因子评分的DataFrame
    返回:
        添加了综合得分的DataFrame
    """
    df = df.copy()
    #输入：包含股票名，短期，长期因子的数据，每个因子的评分列的df
    #输出：返回一个df，包含股票名，短期，长期因子的数据，每个因子的评分列，新增长期、短期、总得分的df
    # 长期得分（基本面）
    long_score_columns = {
        'Volatility_score': LONG_TERM_WEIGHTS['volatility'],
        'PE_score': LONG_TERM_WEIGHTS['pe'],
        'RevenueGrowth_score': LONG_TERM_WEIGHTS['revenue_growth'],
        'FCFMargin_score': LONG_TERM_WEIGHTS['fcf_margin'],
        'NetMargin_score': LONG_TERM_WEIGHTS['net_margin']
    }
    df['LongScore'] = sum(df[col] * weight for col, weight in long_score_columns.items())

    # 短期得分（技术面）
    short_score_columns = {
        'Momentum_score': SHORT_TERM_WEIGHTS['momentum'],
        'VolatilityTemp_score': SHORT_TERM_WEIGHTS['volatility_temp'],
        'RSI_score': SHORT_TERM_WEIGHTS['rsi'],
        'VolumeRatio_score': SHORT_TERM_WEIGHTS['volume_ratio']
    }
    df['ShortScore'] = sum(df[col] * weight for col, weight in short_score_columns.items())

    # 总分
    df['TotalScore'] = df['LongScore'] * LONG_TERM_WEIGHT + df['ShortScore'] * SHORT_TERM_WEIGHT

    return df


def rank_stocks(tickers, start, end, sort_by='TotalScore'):
    """
    完整的股票排名流程

    参数:
        tickers: 股票代码列表
        start: 开始日期
        end: 结束日期
        sort_by: 排序依据 ('TotalScore', 'LongScore', 或 'ShortScore')

    返回:
        排序后的DataFrame
    """
    #输出就是calculate_composite_scores返回的df的排序后结果
    print(f"\n{'=' * 60}")
    print(f"开始分析 {len(tickers)} 只股票...")
    print(f"{'=' * 60}")

    # 步骤1: 获取因子
    df = get_factors(tickers, start, end)

    if df.empty:
        print("⚠️ 没有获取到任何数据")
        return df

    print(f"\n✓ 成功获取 {len(df)} 只股票的数据")

    # 步骤2: 打分
    df = add_scores(df)

    # 步骤3: 计算综合得分
    df = calculate_composite_scores(df)

    # 步骤4: 排序
    df = df.sort_values(sort_by, ascending=False)

    # 显示结果
    print(f"\n{'=' * 60}")
    print("排名结果（按 {} 排序）".format(sort_by))
    print(f"{'=' * 60}")
    print(df[['Ticker', 'LongScore', 'ShortScore', 'TotalScore']].to_string(index=False))
    print(f"{'=' * 60}\n")

    return df

if __name__ == "__main__":
    # 定义要分析的股票
    tickers = ["UAMY", "AAPL", "AMZN", "MSTR", "UUUU", "CRML"]

    # 运行分析
    results = rank_stocks(
        tickers=tickers,
        start="2025-09-01",
        end="2025-10-14",
        sort_by='ShortScore'  # 可以改成 'LongScore' 或 'TotalScore'
    )

    # 查看详细结果（可选）
    if not results.empty:
        print("\n详细数据预览:")
        display_cols = ['Ticker', 'TotalScore', 'ShortScore', 'LongScore']
        print(results[display_cols].head(7).to_string(index=False))
