import gradio as gr
from src.stock_analyzer import analyze_stocks


def format_results(results):
    """格式化输出"""
    output = []

    output.append("=" * 60)
    output.append("📊 股票分析结果")
    output.append("=" * 60)

    # 适合长期持有
    output.append("\n✅ 适合长期持有:")
    if results['long_term']:
        for r in results['long_term']:
            output.append(f"  {r['ticker']} (评分: {r['long_score']:.2f}) - "
                          f"最优策略: {r['best_strategy']['name']} "
                          f"(收益: {r['best_strategy']['return'] * 100:.2f}%)")
    else:
        output.append("  无")

    # 适合短期持有
    output.append("\n⚡ 适合短期持有:")
    if results['short_term']:
        for r in results['short_term']:
            output.append(f"  {r['ticker']} (评分: {r['short_score']:.2f}) - "
                          f"最优策略: {r['best_strategy']['name']} "
                          f"(收益: {r['best_strategy']['return'] * 100:.2f}%)")
    else:
        output.append("  无")

    # 不适合持有
    output.append("\n❌ 不适合持有:")
    if results['not_hold']:
        for r in results['not_hold']:
            output.append(f"  {r['ticker']} (长期评分: {r['long_score']:.2f}, "
                          f"短期评分: {r['short_score']:.2f})"
                          f"最优策略: {r['best_strategy']['name']} "
                          f"(收益: {r['best_strategy']['return'] * 100:.2f}%)"
                          )
    else:
        output.append("  无")

    return "\n".join(output)


def run_analysis(tickers_input, start_date, end_date,current, short_window,
                 long_window, buy_rate, sell_rate):
    try:
        tickers = [t.strip().upper() for t in tickers_input.split(',')]
        results = analyze_stocks(tickers, start_date, end_date,current,
                                 short_window, long_window, buy_rate, sell_rate)
        return format_results(results)
    except Exception as e:
        return f"错误: {str(e)}"


# 创建界面
with gr.Blocks(title="股票评分分析") as app:
    gr.Markdown("#股票评分分析")

    with gr.Row():
        with gr.Column():
            tickers_input = gr.Textbox(
                label="股票代码（逗号分隔）",
                placeholder="AAPL, MSFT, AMZN",
                value="AAPL, UAMY, GOOGL, AMZN, META, NVDA, TSLA"

            )
            start_date = gr.Textbox(label="开始日期", value="2025-08-01")
            end_date = gr.Textbox(label="结束日期", value="2025-10-01")
            current_date = gr.Textbox(label="当前日期", value="2025-11-01")
        with gr.Column():
            short_window = gr.Slider(5, 30, value=7, step=1, label="短期窗口（天）")
            long_window = gr.Slider(15, 300, value=200, step=5, label="长期窗口（天）")
            buy_rate = gr.Slider(0.1, 1.0, value=0.2, step=0.1, label="买入比例")
            sell_rate = gr.Slider(0.1, 1.0, value=0.1, step=0.1, label="卖出比例")

    analyze_btn = gr.Button("开始分析", variant="primary")
    output = gr.Textbox(label="分析结果", lines=25)

    analyze_btn.click(
        fn=run_analysis,
        inputs=[tickers_input, start_date, end_date,current_date, short_window,
                long_window, buy_rate, sell_rate],
        outputs=output
    )

if __name__ == "__main__":
    app.launch()