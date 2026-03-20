import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ページ設定（ブラウザのタブ名など）
st.set_page_config(page_title="Global Market Dashboard", layout="wide")

st.title("📈 証券アナリスト視点：グローバル・マーケット・ダッシュボード")
st.sidebar.header("設定")

# サイドバーで期間を選択できるようにする
period = st.sidebar.selectbox("表示期間", ["1mo", "3mo", "6mo", "1y"], index=1)

# 1. データのダウンロード
tickers = {"S&P 500": "^GSPC", "Nikkei 225": "^N225", "USD/JPY": "USDJPY=X", "US 10Y Yield": "^TNX"}

@st.cache_data # データをキャッシュして高速化（SE的な工夫）
def load_data(p):
    data = yf.download(list(tickers.values()), period=p)['Close'].dropna()
    return data

data = load_data(period)

# 2. メトリクス（現在の値を上部に表示）
col1, col2, col3, col4 = st.columns(4)
col1.metric("S&P 500", f"{data['^GSPC'].iloc[-1]:.1f}")
col2.metric("Nikkei 225", f"{data['^N225'].iloc[-1]:.1f}")
col3.metric("USD/JPY", f"{data['USDJPY=X'].iloc[-1]:.2f}")
col4.metric("US 10Y Yield", f"{data['^TNX'].iloc[-1]:.2f}%")

# 3. グラフ作成（Plotlyを使用）
fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=("US Stock (S&P500)", "Japan Stock (Nikkei 225)", 
                    "Currency (USD/JPY)", "US 10Y Yield vs USD/JPY")
)

# 各グラフの追加
fig.add_trace(go.Scatter(x=data.index, y=data['^GSPC'], name="S&P500"), row=1, col=1)
fig.add_trace(go.Scatter(x=data.index, y=data['^N225'], name="Nikkei"), row=1, col=2)
fig.add_trace(go.Scatter(x=data.index, y=data['USDJPY=X'], name="USD/JPY"), row=2, col=1)

# 金利差vsドル円
fig.add_trace(go.Scatter(x=data.index, y=data['^TNX'], name="US10Y"), row=2, col=2)
fig.add_trace(go.Scatter(x=data.index, y=data['USDJPY=X'], name="USD/JPY (Right)", yaxis='y2', line=dict(dash='dot')), row=2, col=2)

fig.update_layout(height=700, template="plotly_dark", showlegend=False,
                  yaxis2=dict(overlaying='y', side='right'))

# Streamlitの画面にPlotlyを表示
st.plotly_chart(fig, use_container_width=True)

st.write("※ 右下の点線はUSD/JPY（右軸）を示しています。金利と為替の相関を確認してください。")