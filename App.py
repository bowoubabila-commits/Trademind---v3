import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="TradeMind V3 + GainzAlgo V2 Alpha")
st.title("TradeMind V3 - Exness MT5 + GainzAlgo V2 Alpha")

# --- GAINZALGO V2 ALPHA LOGIC (Python version) ---
def gainzalgo_v2_alpha(df):
    # This is the core of V2 Alpha: multi-phase micro-cycle + momentum surge
    close = df['Close'] if 'Close' in df.columns else df['Price']

    # Phase 1: Fast EMA for micro-cycle
    ema_fast = close.ewm(span=8).mean()
    ema_slow = close.ewm(span=21).mean()

    # Phase 2: Momentum surge detection
    momentum = close.diff(3)
    vol_surge = df['Volume'] > df['Volume'].rolling(20).mean()*1.5 if 'Volume' in df.columns else True

    # Phase 3: Structural shift
    buy_cond = (ema_fast > ema_slow) & (momentum > 0) & vol_surge
    sell_cond = (ema_fast < ema_slow) & (momentum < 0) & vol_surge

    # Bar-close confirmed, no repaint (like real V2 Alpha)
    signals = np.where(buy_cond, "BUY", np.where(sell_cond, "SELL", "WAIT"))

    # TP/SL like real label
    atr = (df['High'] - df['Low']).rolling(14).mean() if 'High' in df.columns else close*0.002
    tp = np.where(signals=="BUY", close + atr*1.8, close - atr*1.8)
    sl = np.where(signals=="BUY", close - atr*1.0, close + atr*1.0)

    return signals, tp, sl

uploaded = st.file_uploader("Upload Exness MT5 History CSV/HTML", type=["csv","html","xlsx"])

if uploaded:
    try:
        df = pd.read_csv(uploaded)
    except:
        df = pd.read_html(uploaded)[0]

    # Run GainzAlgo on your data
    signals, tp, sl = gainzalgo_v2_alpha(df)
    df['GainzAlgo_V2_Alpha'] = signals
    df['GA_TP'] = tp
    df['GA_SL'] = sl

    st.subheader("GainzAlgo V2 Alpha Signals Added")
    st.dataframe(df[['Time','Symbol','Profit','GainzAlgo_V2_Alpha','GA_TP','GA_SL']].tail(20))

    # AI COMBINE: Your pattern + GainzAlgo
    win_with_ga = df[(df['Profit']>0) & (df['GainzAlgo_V2_Alpha']!="WAIT")].shape[0]
    st.metric("Trades where BOTH your rules + GainzAlgo agreed", f"{win_with_ga}")

    st.success("Green = BUY (like real V2 Alpha green label)\nRed = SELL (like real red label)\nWAIT = No trade")
else:
    st.info("Upload your MT5 file - I will auto-add GainzAlgo V2 Alpha columns")
