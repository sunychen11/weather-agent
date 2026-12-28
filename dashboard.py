import json
import pandas as pd
import streamlit as st
import plotly.express as px
with open("agent_state.json") as f:
    state = json.load(f)
try:
    with open("agent_state.json") as f:
        state = json.load(f)
except FileNotFoundError:
    st.info("No saved weather readings yet. Run the agent to collect history.")
    st.stop()
except json.JSONDecodeError:
    st.error("Saved weather history is unreadable right now. Check the memory file and try again.")
    st.stop()
if not state["history"]:
    st.info("No saved weather readings yet. Run the agent to collect history.")
    st.stop()
df = pd.DataFrame(state["history"])
df["time"] = pd.to_datetime(df["time"])
latest_time = df["time"].max()
cutoff = latest_time - pd.Timedelta(hours=24)
last_24h = df[df["time"] >= cutoff].copy()
hottest = last_24h.loc[last_24h["temp_c"].idxmax()]
coldest = last_24h.loc[last_24h["temp_c"].idxmin()]
def to_f(c):
    return round(c * 9/5 + 32, 1)

st.metric(f"High ({hottest['time'].strftime('%a %I %p')})", f"{to_f(hottest['temp_c'])} °F")
st.metric(f"Low ({coldest['time'].strftime('%a %I %p')})", f"{to_f(coldest['temp_c'])} °F")
st.caption(f"Latest reading: {latest_time} · Readings in last 24h: {len(last_24h)}")
last_24h["temp_f"] = to_f(last_24h["temp_c"])
fig = px.line(
    last_24h,
    x="time",
    y="temp_f",
    labels={"time": "Time", "temp_f": "Temperature (°F)"},
)
st.plotly_chart(fig)
def packing_advice(low_c, high_c):
    advice = []
    if low_c < 5:
        advice.append("Pack warm layers for cold nights at Upper Pines.")
    if high_c > 25:
        advice.append("Pack light, breathable clothing for warm afternoons.")
    if not advice:
        advice.append("Mild conditions overall; bring a light layer just in case.")
    return advice

st.subheader("Packing Advice")
for tip in packing_advice(coldest["temp_c"], hottest["temp_c"]):
    st.write(tip)