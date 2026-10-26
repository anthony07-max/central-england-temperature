"""Interactive explorer for the Central England Temperature series.
Run: streamlit run app/streamlit_app.py (after run_pipeline.sh)."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

PROC = Path(__file__).resolve().parents[1] / "data" / "processed"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
st.set_page_config(page_title="Central England Temperature", layout="wide")
st.title("Central England Temperature, 1659 to today")
st.caption("Data: Met Office Hadley Centre HadCET (www.metoffice.gov.uk/hadobs), Open Government Licence. Latest year is provisional.")

m = pd.read_csv(PROC / "cet_monthly.csv")
ext = pd.read_csv(PROC / "extremes_by_year.csv")
gs = pd.read_csv(PROC / "growing_season.csv")

c1, c2 = st.columns([1, 3])
period = c1.selectbox("Period", ["Annual"] + MONTHS)
b0, b1 = c1.slider("Baseline", 1659, 2025, (1961, 1990))
smooth = c1.slider("Rolling average (years)", 1, 31, 11)
col = "annual" if period == "Annual" else period
s = m[m.complete] if period == "Annual" else m
s = s[["year", col]].dropna()
base = s[s.year.between(b0, b1)][col].mean()
s = s.assign(anomaly=s[col] - base, rolling=s[col].rolling(smooth, center=True).mean())
fig = px.bar(s, x="year", y="anomaly", color="anomaly", color_continuous_scale="RdBu_r", color_continuous_midpoint=0,
             labels={"anomaly": f"°C vs {b0}-{b1}"})
c2.plotly_chart(fig, width="stretch")
c1.metric(f"{b0}-{b1} mean", f"{base:.2f}°C")
c1.metric("Last 10 values mean", f"{s[col].tail(10).mean():.2f}°C", f"{s[col].tail(10).mean() - base:+.2f}")
st.subheader(f"Warmest and coldest: {period}")
a, b = st.columns(2)
a.dataframe(s.nlargest(10, col)[["year", col]].reset_index(drop=True))
b.dataframe(s.nsmallest(10, col)[["year", col]].reset_index(drop=True))

st.subheader("Extremes from daily data (1878 on)")
metric = st.radio("Measure", ["frost_days", "hot_days", "very_hot_days", "tmax"], horizontal=True)
st.plotly_chart(px.line(ext, x="year", y=metric), width="stretch")
st.subheader("Thermal growing season length (days)")
st.plotly_chart(px.line(gs, x="year", y="growing_season_days"), width="stretch")
