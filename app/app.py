import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from preprocessing import load_clean

st.set_page_config(page_title="Melbourne Train Delays", page_icon="🚆")
st.title("🚆 Melbourne Train Delay Predictor")
st.caption("Live data from Transport Victoria, collected every 10 minutes.")


@st.cache_data(ttl=600)
def get_data():
    return load_clean()


df = get_data()

lines = sorted(df["line"].dropna().unique())
choice = st.selectbox("Line", ["All lines"] + lines)
view = df if choice == "All lines" else df[df["line"] == choice]

c1, c2, c3 = st.columns(3)
c1.metric("Observations", f"{len(view):,}")
c2.metric("Median delay", f"{view['delay_min'].median():.1f} min")
c3.metric("Over 5 min late", f"{(view['delay_min'] > 5).mean():.1%}")

st.subheader("Average delay by line")
st.bar_chart(df.groupby("line")["delay_min"].mean().sort_values())

st.subheader("Average delay by hour")
st.line_chart(view.groupby("hour")["delay_min"].mean())

st.info("🚧 Delay predictions coming once enough data is collected.")