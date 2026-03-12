import time

import streamlit as st

from nvda_tracker import alert_message, format_quote_line, get_quote


st.set_page_config(page_title="AI Investor — NVDA Tracker", layout="centered")

st.title("NVDA Tracker")
st.caption("Powered by Yahoo Finance (yfinance).")

with st.sidebar:
    st.header("Settings")
    symbol = st.text_input("Symbol", value="NVDA").strip() or "NVDA"
    target = st.number_input("Target price (optional)", min_value=0.0, value=185.0, step=1.0)
    auto_refresh = st.toggle("Auto-refresh", value=False)
    refresh_seconds = st.slider("Refresh interval (seconds)", 5, 300, 30, disabled=not auto_refresh)


@st.cache_data(ttl=10)
def _cached_quote(sym: str):
    return get_quote(sym)


def render(sym: str, target_price: float):
    quote = _cached_quote(sym)

    st.subheader("Quote")
    st.code(format_quote_line(quote))

    c1, c2, c3 = st.columns(3)
    c1.metric("Price", f"{quote['price']:.2f} {quote['currency']}")
    c2.metric("Change", f"{quote['change']:+.2f}", f"{quote['change_pct']:+.2f}%")
    c3.metric("Previous close", f"{quote['previous_close']:.2f} {quote['currency']}")

    st.subheader("Alert")
    msg = alert_message(quote, target_price=target_price)
    if quote["price"] < target_price:
        st.error(msg)
    else:
        st.success(msg)


if st.button("Refresh now"):
    _cached_quote.clear()

render(symbol, float(target))

if auto_refresh:
    time.sleep(refresh_seconds)
    st.rerun()

