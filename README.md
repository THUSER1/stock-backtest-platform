# Multi-Factor Stock Backtesting Platform

A Python-based platform for **multi-stock analysis, factor scoring, and strategy backtesting**, featuring a **Gradio web interface** for interactive parameter tuning and real-time result visualization.

## Features
- **10+ Factor Scoring**  
  Multi-factor ranking including momentum, volatility, mean reversion, and volume indicators.
- **4 Trading Strategies**  
  2 Moving average, RSI and Bollinger Bands
- **Data Collection Module**  
  Automated stock data retrieval and preprocessing.
- **Gradio Web UI**  
  Real-time visualization, interactive controls, and adjustable strategy parameters.


## Project Structure
```
stock_backtest/
├── src/
│ ├── app.py                    # Gradio interface
│ ├── backtest.py              
│ ├── factor_selection.py       # Multi-factor scoring
│ ├── get_data.py               # Data collection
│ ├── ma_strategy.py            # Moving average strategy
│ ├── rsi_strategy.py           # RSI strategy
│ ├── bollinger_strategy.py     # Bollinger Bands strategy
│ ├── stock_analyzer.py 
│ └── main.py # Entry point

```
