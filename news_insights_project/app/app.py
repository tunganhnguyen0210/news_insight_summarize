import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

st.set_page_config(page_title="News Summaries & Insights", layout="wide")
st.title("📰 Tóm tắt & Insights tin tức")

data_path = Path("data/processed/news_enriched.csv")
if not data_path.exists():
    st.warning("Chưa có dữ liệu `news_enriched.csv`. Đang dùng mẫu `news_sample.csv`.")
    data_path = Path("data/processed/news_sample.csv")

df = pd.read_csv(data_path)

# Sidebar filters
st.sidebar.header("Bộ lọc")
topics = ["(Tất cả)"] + sorted([t for t in df["topic"].dropna().unique() if t])
topic = st.sidebar.selectbox("Chủ đề", topics)
search = st.sidebar.text_input("Tìm kiếm (từ khóa)")

filtered = df.copy()
if topic != "(Tất cả)":
    filtered = filtered[filtered["topic"] == topic]
if search:
    filtered = filtered[filtered["content_clean"].str.contains(search, case=False, na=False) | 
                        filtered["summary"].str.contains(search, case=False, na=False)]

st.subheader(f"Kết quả: {len(filtered)} bài")
st.dataframe(filtered[["source","topic","url","summary","keywords"]].head(100))

st.subheader("📈 Top chủ đề")
topic_counts = df["topic"].value_counts().head(10)
fig = plt.figure()
topic_counts.plot(kind="bar")
plt.title("Số lượng bài theo chủ đề")
plt.xlabel("Chủ đề")
plt.ylabel("Số bài")
st.pyplot(fig)

st.subheader("🔎 Xem từng bài")
for _, row in filtered.head(20).iterrows():
    with st.expander(f"{row.get('source','')} — {row.get('url','')}"):
        st.markdown(f"**Chủ đề:** {row.get('topic','')}")
        st.markdown(f"**Tóm tắt:** {row.get('summary','')}")
        st.markdown(f"**Từ khóa:** {row.get('keywords','')}")
        st.markdown("---")
        st.markdown(f"**Nội dung gốc (rút gọn):** {str(row.get('content_clean',''))[:800]}...")
