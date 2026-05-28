import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="글로벌 주식 비교 분석기",
    layout="wide"
)

st.title("📈 글로벌 주식 비교 분석기")
st.markdown("한국 및 미국 주요 주식의 수익률과 차트를 한눈에 비교하세요.")

# 대표 종목 리스트
stocks = {
    # 미국
    "Apple": "AAPL",
    "Microsoft": "MSFT",
    "NVIDIA": "NVDA",
    "Tesla": "TSLA",
    "Amazon": "AMZN",
    "Google": "GOOGL",
    "Meta": "META",

    # 한국
    "삼성전자": "005930.KS",
    "SK하이닉스": "000660.KS",
    "LG에너지솔루션": "373220.KS",
    "현대차": "005380.KS",
    "NAVER": "035420.KS",
    "카카오": "035720.KS",
}

# 사이드바
st.sidebar.header("설정")

selected_stocks = st.sidebar.multiselect(
    "비교할 종목 선택",
    list(stocks.keys()),
    default=["Apple", "삼성전자"]
)

period = st.sidebar.selectbox(
    "조회 기간",
    ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
    index=3
)

if len(selected_stocks) == 0:
    st.warning("최소 1개 이상의 종목을 선택하세요.")
    st.stop()

# 데이터 다운로드
tickers = [stocks[name] for name in selected_stocks]

@st.cache_data
def load_data(tickers, period):
    data = yf.download(
        tickers,
        period=period,
        auto_adjust=True,
        progress=False
    )
    return data

data = load_data(tickers, period)

# 가격 데이터 추출
close_data = data["Close"]

# 단일 종목 예외 처리
if len(tickers) == 1:
    close_data = close_data.to_frame()

# 수익률 계산
returns = (
    (close_data.iloc[-1] / close_data.iloc[0] - 1) * 100
).round(2)

# 수익률 카드
st.subheader("📊 누적 수익률 비교")

cols = st.columns(len(selected_stocks))

for idx, stock_name in enumerate(selected_stocks):
    ticker = stocks[stock_name]
    value = returns[ticker]

    cols[idx].metric(
        label=stock_name,
        value=f"{value}%"
    )

# 정규화 차트
st.subheader("📈 정규화 가격 비교 차트")

normalized = close_data / close_data.iloc[0] * 100

fig = go.Figure()

for stock_name in selected_stocks:
    ticker = stocks[stock_name]

    fig.add_trace(
        go.Scatter(
            x=normalized.index,
            y=normalized[ticker],
            mode="lines",
            name=stock_name
        )
    )

fig.update_layout(
    height=600,
    xaxis_title="날짜",
    yaxis_title="정규화 가격 (시작=100)",
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)

# 거래량 차트
st.subheader("📦 거래량")

volume_data = data["Volume"]

if len(tickers) == 1:
    volume_data = volume_data.to_frame()

vol_fig = go.Figure()

for stock_name in selected_stocks:
    ticker = stocks[stock_name]

    vol_fig.add_trace(
        go.Bar(
            x=volume_data.index,
            y=volume_data[ticker],
            name=stock_name,
            opacity=0.6
        )
    )

vol_fig.update_layout(
    height=500,
    barmode="group",
    xaxis_title="날짜",
    yaxis_title="거래량"
)

st.plotly_chart(vol_fig, use_container_width=True)

# 최근 데이터
st.subheader("📋 최근 종가 데이터")

latest_prices = close_data.tail()

latest_prices.columns = selected_stocks

st.dataframe(
    latest_prices.style.format("{:.2f}"),
    use_container_width=True
)

# 설명
with st.expander("💡 사용 팁"):
    st.markdown("""
    - 한국 주식은 `.KS` 티커를 사용합니다.
    - 정규화 차트는 시작 가격을 100으로 맞춰 수익률 비교가 쉽습니다.
    - 미국/한국 주식을 동시에 비교할 수 있습니다.
    """)
