import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# 1. ページ設定
st.set_page_config(page_title="Macro Analysis Dashboard", layout="wide")
st.title("📊 マクロ経済指標分析ダッシュボード")

# 2. サイドバーの設定（プルダウン）
st.sidebar.header("分析設定")
period = st.sidebar.selectbox("表示期間", ["3mo", "6mo", "1y", "2y", "5y"], index=1)

# 比較したい経済指標の辞書
macro_indicators = {
    "米10年債利回り (US10Y)": "^TNX",
    "ドル円 (USD/JPY)": "USDJPY=X",
    "恐怖指数 (VIX)": "^VIX",
    "ゴールド (Gold)": "GC=F",
    "原油 (Crude Oil)": "CL=F",
    "日経平均 (Nikkei225)": "^N225"
}

# プルダウンで指標を選択
selected_label = st.sidebar.selectbox("比較する経済指標を選択", list(macro_indicators.keys()))
selected_ticker = macro_indicators[selected_label]

# 3. データのダウンロード
@st.cache_data
def load_market_data(p, ticker):
    # S&P500（基準）と選択された指標をダウンロード
    target_tickers = ["^GSPC", ticker]
    df = yf.download(target_tickers, period=p)['Close'].dropna()
    return df

df_plot = load_market_data(period, selected_ticker)

# 4. メインチャートの作成（2画面：株価と指標）
fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                    vertical_spacing=0.1, subplot_titles=("S&P 500", selected_label))

# 上段：S&P 500
fig.add_trace(go.Scatter(x=df_plot.index, y=df_plot['^GSPC'], name="S&P 500", line=dict(color='cyan')), row=1, col=1)

# 下段：選択された経済指標
fig.add_trace(go.Scatter(x=df_plot.index, y=df_plot[selected_ticker], name=selected_label, line=dict(color='orange')), row=2, col=1)

fig.update_layout(height=800, template="plotly_dark", showlegend=False)
st.plotly_chart(fig, use_container_width=True)

# 5. 証券アナリスト的ミニ解説（動的表示）
st.subheader("💡 分析のポイント")
if "VIX" in selected_label:
    st.info("VIX指数が20を超えると市場の不安が高まっている兆候、30を超えるとパニック売り（セリングクライマックス）の可能性があります。")
elif "US10Y" in selected_label:
    st.info("米10年債利回りの上昇は、一般的にハイテク株（成長株）の割高感を意識させ、株価の重石になる傾向があります。")
elif "USD/JPY" in selected_label:
    st.info("円安・ドル高は、日本の輸出企業の利益を押し上げる一方、米国の輸入物価上昇を通じたインフレ圧力になる側面があります。")
