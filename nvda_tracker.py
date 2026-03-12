import datetime as _dt
import os
import random
import sys
from typing import Any, Dict, Optional

import yfinance as yf
from investor_agent_simple import run_nvda_agents


Quote = Dict[str, Any]


def _mock_quote(symbol: str) -> Quote:
    symbol = symbol.upper()
    # Reasonable-looking defaults; tweak as you like.
    base_map = {
        "NVDA": 185.0,
        "AAPL": 180.0,
        "MSFT": 420.0,
        "TSLA": 210.0,
        "SPY": 510.0,
        "QQQ": 440.0,
    }
    base = float(base_map.get(symbol, 100.0))

    prev_close = base + random.uniform(-2.5, 2.5)
    price = prev_close + random.uniform(-4.0, 4.0)
    change = price - prev_close
    change_pct = (change / prev_close * 100.0) if prev_close else 0.0

    return {
        "symbol": symbol,
        "price": float(price),
        "previous_close": float(prev_close),
        "change": float(change),
        "change_pct": float(change_pct),
        "currency": "USD",
        "timestamp_utc": _dt.datetime.utcnow(),
        "source": "mock",
    }


def _yfinance_quote(symbol: str) -> Quote:
    symbol = symbol.upper()
    ticker = yf.Ticker(symbol)
    info = ticker.fast_info  # lightweight accessor

    price = float(info.last_price)
    prev_close = float(info.previous_close)
    change = price - prev_close
    change_pct = (change / prev_close * 100) if prev_close else 0.0

    return {
        "symbol": symbol,
        "price": price,
        "previous_close": prev_close,
        "change": change,
        "change_pct": change_pct,
        "currency": info.currency,
        "timestamp_utc": _dt.datetime.utcnow(),
        "source": "yfinance",
    }


def get_quote(symbol: str = "NVDA", provider: str = "yfinance") -> Quote:
    """
    Fetch a quote snapshot.

    provider:
    - "mock": random simulated data (fast, offline-friendly)
    - "yfinance": live data via Yahoo Finance (may timeout)

    Returns a dict with:
    - symbol, price, previous_close, change, change_pct, currency, timestamp_utc, source
    """
    provider = (provider or "yfinance").strip().lower()
    if provider == "mock":
        return _mock_quote(symbol)
    return _yfinance_quote(symbol)


def format_quote_line(quote: Quote) -> str:
    arrow = "▲" if quote["change"] > 0 else "▼" if quote["change"] < 0 else "■"
    ts = quote["timestamp_utc"].strftime("%Y-%m-%d %H:%M:%S")
    src = quote.get("source", "?")
    return (
        f'{quote["symbol"]} {quote["price"]:.2f} {quote["currency"]}  '
        f'{arrow} {quote["change"]:+.2f} ({quote["change_pct"]:+.2f}%)  '
        f"@ {ts} UTC  [{src}]"
    )


def alert_message(quote: Quote, target_price: Optional[float] = None) -> Optional[str]:
    if target_price is None:
        return None
    if quote["price"] < target_price:
        return f"Price below target: {quote['price']:.2f} < {target_price:.2f}"
    return f"Above target: {quote['price']:.2f} ≥ {target_price:.2f}"


def main() -> None:
    provider = os.getenv("AI_INVESTOR_DATA", "yfinance")
    quote = get_quote("NVDA", provider=provider)
    print(format_quote_line(quote))


if __name__ == "__main__":
    main()


def _is_streamlit_run() -> bool:
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx

        return get_script_run_ctx() is not None
    except Exception:
        return False


def streamlit_app() -> None:
    import time

    import streamlit as st
    import streamlit.components.v1 as components

    # Inject iOS/PWA-related meta tags before page config,
    # so that iOS 上可以以 fullscreen 模式运行，并设置 App 名称和状态栏颜色。
    components.html(
        """
        <meta name="apple-mobile-web-app-capable" content="yes">
        <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
        <meta name="apple-mobile-web-app-title" content="AI Investor NVDA">
        <meta name="mobile-web-app-capable" content="yes">
        """,
        height=0,
    )

    st.set_page_config(page_title="AI Investor — Tracker", layout="centered")
    st.markdown(
        """
        <style>
          /* Bloomberg-ish dark terminal look */
          html, body, [class*="css"]  { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; }
          .stApp { background: radial-gradient(1200px 800px at 10% 0%, rgba(0,229,255,0.08), rgba(10,14,23,0) 60%), #0A0E17; }
          h1, h2, h3 { letter-spacing: 0.5px; }
          .ai-card {
            border: 1px solid rgba(0,229,255,0.25);
            background: linear-gradient(180deg, rgba(15,23,42,0.95), rgba(10,14,23,0.92));
            box-shadow: 0 0 0 1px rgba(0,229,255,0.12) inset, 0 10px 30px rgba(0,0,0,0.35);
            border-radius: 14px;
            padding: 18px 18px 14px 18px;
          }
          .ai-ticker {
            display:flex;
            align-items: baseline;
            gap: 14px;
            padding: 8px 12px;
            border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.08);
            background: rgba(0,0,0,0.25);
          }
          .ai-symbol { font-size: 22px; font-weight: 700; color: #E6EDF3; }
          .ai-price  { font-size: 44px; font-weight: 800; color: #E6EDF3; line-height: 1.05; }
          .ai-ccy    { font-size: 16px; opacity: 0.85; }
          .ai-chip {
            display:inline-flex;
            align-items:center;
            gap: 8px;
            padding: 6px 10px;
            border-radius: 999px;
            border: 1px solid rgba(0,229,255,0.25);
            color: #00E5FF;
            background: rgba(0,229,255,0.08);
            font-size: 13px;
            margin-left: 10px;
          }
          .ai-grid { display:grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; margin-top: 14px; }
          .ai-metric {
            border: 1px solid rgba(255,255,255,0.08);
            background: rgba(15,23,42,0.55);
            border-radius: 12px;
            padding: 12px 12px 10px 12px;
          }
          .ai-label { font-size: 12px; opacity: 0.75; margin-bottom: 6px; }
          .ai-value { font-size: 26px; font-weight: 800; }
          .ai-sub   { font-size: 12px; opacity: 0.75; margin-top: 4px; }
          .ai-up { color: #22C55E; }
          .ai-dn { color: #EF4444; }
          .ai-flat { color: #A1A1AA; }
          div[data-testid="stMetricValue"] { font-size: 28px; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title("AI Investor — Tracker")
    st.caption("先用模拟数据确保页面可显示；随时可切回 yfinance。")

    with st.sidebar:
        st.header("设置")
        symbol = st.text_input("Symbol", value="NVDA").strip() or "NVDA"

        provider = st.selectbox("数据源", options=["mock", "yfinance"], index=0)
        target = st.number_input("目标价 (可选)", min_value=0.0, value=185.0, step=1.0)
        enable_browser_notifications = st.toggle("弹窗提醒（浏览器通知）", value=False)
        notify_threshold = st.number_input("通知阈值（跌破触发）", min_value=0.0, value=186.0, step=0.5)

        auto_refresh = st.toggle("自动刷新", value=False)
        refresh_seconds = st.slider("刷新间隔 (秒)", 1, 60, 5, disabled=not auto_refresh)
        auto_ai = st.toggle("自动 AI 投研", value=False)
        auto_ai_minutes = st.slider("AI 复盘间隔 (分钟)", 5, 120, 30, disabled=not auto_ai)

    @st.cache_data(ttl=2)
    def _cached_quote(sym: str, prov: str) -> Quote:
        # Seed mock data to look stable across reruns unless you hit Refresh.
        if prov == "mock":
            random.seed(f"{sym}-{_dt.datetime.utcnow().strftime('%Y%m%d%H%M')}")
        return get_quote(sym, provider=prov)

    if st.sidebar.button("初始化"):
        # Reset lightweight runtime state (cache + notification throttling).
        try:
            _cached_quote.clear()
        except Exception:
            pass
        for k in ["_last_browser_notify_ts"]:
            st.session_state.pop(k, None)
        st.rerun()

    if st.button("Refresh now"):
        _cached_quote.clear()

    try:
        quote = _cached_quote(symbol, provider)
        # Browser notifications (throttled)
        if enable_browser_notifications and quote["price"] < float(notify_threshold):
            now_ts = time.time()
            last_ts = float(st.session_state.get("_last_browser_notify_ts", 0.0))
            if now_ts - last_ts >= 60.0:
                st.session_state["_last_browser_notify_ts"] = now_ts
                title = f"{quote['symbol']} 跌破 {float(notify_threshold):.2f}"
                body = f"当前 {quote['price']:.2f} {quote['currency']}（目标 {float(target):.2f}）"
                components.html(
                    f"""
                    <script>
                      (function() {{
                        const title = {title!r};
                        const body = {body!r};
                        if (!("Notification" in window)) {{
                          console.warn("This browser does not support notifications.");
                          return;
                        }}
                        function show() {{
                          try {{
                            new Notification(title, {{ body }});
                          }} catch (e) {{
                            console.warn("Notification failed:", e);
                          }}
                        }}
                        if (Notification.permission === "granted") {{
                          show();
                        }} else if (Notification.permission === "default") {{
                          Notification.requestPermission().then((permission) => {{
                            if (permission === "granted") show();
                          }});
                        }} else {{
                          // denied: do nothing (we'll show an on-page hint)
                        }}
                      }})();
                    </script>
                    """,
                    height=0,
                )

        direction = "ai-up" if quote["change"] > 0 else "ai-dn" if quote["change"] < 0 else "ai-flat"
        arrow = "▲" if quote["change"] > 0 else "▼" if quote["change"] < 0 else "■"
        ts = quote["timestamp_utc"].strftime("%Y-%m-%d %H:%M:%S")

        st.markdown('<div class="ai-card">', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="ai-ticker">
              <div class="ai-symbol">{quote["symbol"]}</div>
              <div class="ai-price">{quote["price"]:.2f}</div>
              <div class="ai-ccy">{quote["currency"]}</div>
              <div class="ai-chip">{arrow} {quote["change"]:+.2f} ({quote["change_pct"]:+.2f}%)</div>
            </div>
            <div class="ai-sub">UTC {ts} · source: {quote.get("source","?")}</div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="ai-grid">
              <div class="ai-metric">
                <div class="ai-label">Change</div>
                <div class="ai-value {direction}">{quote["change"]:+.2f}</div>
                <div class="ai-sub">{quote["change_pct"]:+.2f}%</div>
              </div>
              <div class="ai-metric">
                <div class="ai-label">Previous close</div>
                <div class="ai-value">{quote["previous_close"]:.2f}</div>
                <div class="ai-sub">{quote["currency"]}</div>
              </div>
              <div class="ai-metric">
                <div class="ai-label">Target</div>
                <div class="ai-value">{float(target):.2f}</div>
                <div class="ai-sub">{quote["currency"]}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.subheader("Alert")
        msg = alert_message(quote, target_price=float(target))
        if quote["price"] < float(target):
            st.error(msg)
        else:
            st.success(msg)

        st.subheader("AI 投研（DeepSeek）")
        # 缓存最后一次分析结果，避免每次刷新都重新调用
        if "ai_nvda_analysis" not in st.session_state:
            st.session_state["ai_nvda_analysis"] = None
        if "ai_nvda_last_ts" not in st.session_state:
            st.session_state["ai_nvda_last_ts"] = 0.0

        if st.button("运行 AI 投研"):
            with st.spinner("正在调用 DeepSeek 进行调研与策略分析..."):
                try:
                    st.session_state["ai_nvda_analysis"] = run_nvda_agents()
                    st.session_state["ai_nvda_last_ts"] = time.time()
                except Exception as e:
                    st.error(f"调用 DeepSeek API 时出错：{e}")

        # 自动 AI 投研：配合自动刷新，每隔一段时间自动跑一次
        if auto_ai:
            now_ai = time.time()
            interval = float(auto_ai_minutes) * 60.0
            last_ai = float(st.session_state.get("ai_nvda_last_ts", 0.0))
            if now_ai - last_ai >= interval:
                with st.spinner("自动 AI 投研中..."):
                    try:
                        st.session_state["ai_nvda_analysis"] = run_nvda_agents()
                        st.session_state["ai_nvda_last_ts"] = now_ai
                    except Exception as e:
                        st.error(f"自动调用 DeepSeek API 时出错：{e}")

        if st.session_state.get("ai_nvda_analysis"):
            st.markdown("##### 最新 AI 观点")
            st.markdown(st.session_state["ai_nvda_analysis"])

        if enable_browser_notifications:
            st.caption("已开启浏览器通知：首次触发时浏览器会询问是否允许通知权限。若你点了“禁止”，需要在浏览器站点设置里重新开启。")
    except Exception as e:
        st.error(f"获取数据失败：{e}")
        st.info("你可以先把侧边栏的数据源切到 mock，确认页面正常显示。")

    if auto_refresh:
        time.sleep(refresh_seconds)
        st.rerun()


# If the user runs: streamlit run nvda_tracker.py
if _is_streamlit_run():
    streamlit_app()
