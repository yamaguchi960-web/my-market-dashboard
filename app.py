import streamlit as st
import yfinance as yf
import plotly.graph_objects as go

# 1. ページ設定
st.set_page_config(page_title="Stock Analysis Dashboard", layout="wide")
st.title("🔍 個別銘柄・財務分析ダッシュボード")

# 2. サイドバー：銘柄選択
st.sidebar.header("銘柄選択")
# お気に入り銘柄リスト（辞書形式で管理）
stock_list = {
    "ソニーG (6758.T)": "6758.T",
    "任天堂 (7974.T)": "7974.T",
    "セガサミー (6460.T)": "6460.T",
    "カプコン (9697.T)": "9697.T",
    "スクエニHD (9684.T)": "9684.T",
    "トヨタ (7203.T)": "7203.T",
    "Apple (AAPL)": "AAPL",
    "NVIDIA (NVDA)": "NVDA"
}
selected_stock_name = st.sidebar.selectbox("銘柄を選んでください", list(stock_list.keys()))
ticker_symbol = stock_list[selected_stock_name]

# 3. データの取得（キャッシュを利用）
@st.cache_data
def get_stock_info(symbol):
    t = yf.Ticker(symbol)
    return t.info, t.history(period="1y")

info, hist = get_stock_info(ticker_symbol)

# 4. 財務指標の表示（Metrics）
st.subheader(f"📊 {info.get('longName', selected_stock_name)} の主要指標")

col1, col2, col3, col4 = st.columns(4)

# 数値を読みやすくフォーマットする関数（SE的な工夫）
def format_num(num):
    if num is None: return "N/A"
    if num > 1e12: return f"{num/1e12:.2f}兆"
    if num > 1e8: return f"{num/1e8:.1f}億"
    return f"{num:,.0f}"

with col1:
    st.metric("時価総額", format_num(info.get('marketCap')))
with col2:
    st.metric("企業価値 (EV)", format_num(info.get('enterpriseValue')))
with col3:
    st.metric("予想PER (Forward)", f"{info.get('forwardPE', 'N/A')}倍")
with col4:
    st.metric("EPS (Trailing)", f"{info.get('trailingEps', 'N/A')}円")

# 5. 株価チャートの表示
st.subheader("📈 株価推移 (直近1年)")
fig = go.Figure()
fig.add_trace(go.Scatter(x=hist.index, y=hist['Close'], name="株価", line=dict(color='cyan')))
fig.update_layout(template="plotly_dark", height=500, margin=dict(l=20, r=20, t=20, b=20))
st.plotly_chart(fig, use_container_width=True)

# 6. 証券アナリストの視点：プチ分析
st.info(f"""
**【分析メモ】**
- **PER:** 業界平均や過去の自社平均と比較して割安か判断します。
- **EV:** 時価総額に負債を加え、現金を差し引いた「買収コスト」に近い概念です。
- **配当利回り:** 現在 {info.get('dividendYield', 0)*100:.2f}% です。
""")
