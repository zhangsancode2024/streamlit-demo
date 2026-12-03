import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="数据分析小工具", page_icon="📊", layout="wide")

st.title("📊 数据分析与可视化小工具")
st.markdown("上传 CSV 文件，快速预览数据并生成交互式图表。")

# ---------- 侧边栏：文件上传 ----------
with st.sidebar:
    st.header("⚙️ 配置")
    uploaded_file = st.file_uploader("上传 CSV 文件", type=["csv"])
    st.caption("未上传时使用内置示例数据")

# ---------- 读取数据 ----------
@st.cache_data
def load_default():
    return pd.DataFrame({
        "日期": pd.date_range("2024-01-01", periods=30, freq="D"),
        "销售额": [100 + i * 5 + (i % 7) * 10 for i in range(30)],
        "订单数": [20 + i % 10 for i in range(30)],
        "地区": ["华东", "华北", "华南", "西南"] * 7 + ["华东", "华北"],
    })

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"读取文件失败：{e}")
        st.stop()
else:
    df = load_default()

# ---------- 数据预览 ----------
st.subheader("1️⃣ 数据预览")
col1, col2, col3 = st.columns(3)
col1.metric("行数", len(df))
col2.metric("列数", df.shape[1])
col3.metric("缺失值", int(df.isna().sum().sum()))

st.dataframe(df.head(20), use_container_width=True)

with st.expander("查看统计描述"):
    st.write(df.describe(include="all"))

# ---------- 数据筛选 ----------
st.subheader("2️⃣ 数据筛选")
num_cols = df.select_dtypes(include="number").columns.tolist()
cat_cols = df.select_dtypes(exclude="number").columns.tolist()

filtered = df.copy()
if cat_cols:
    sel_col = st.selectbox("按类别列筛选", ["（不筛选）"] + cat_cols)
    if sel_col != "（不筛选）":
        options = df[sel_col].dropna().unique().tolist()
        chosen = st.multiselect(f"选择 {sel_col} 的值", options, default=options)
        filtered = filtered[filtered[sel_col].isin(chosen)]

st.write(f"筛选后共 **{len(filtered)}** 行")
st.dataframe(filtered, use_container_width=True)

# ---------- 可视化 ----------
st.subheader("3️⃣ 交互式图表")
if num_cols:
    chart_type = st.radio("图表类型", ["折线图", "柱状图", "散点图"], horizontal=True)
    x_col = st.selectbox("X 轴", df.columns.tolist(), index=0)
    y_col = st.selectbox("Y 轴", num_cols, index=0)

    if chart_type == "折线图":
        fig = px.line(filtered, x=x_col, y=y_col, markers=True, title=f"{y_col} 随 {x_col} 变化")
    elif chart_type == "柱状图":
        fig = px.bar(filtered, x=x_col, y=y_col, title=f"{y_col} 柱状图")
    else:
        color = cat_cols[0] if cat_cols else None
        fig = px.scatter(filtered, x=x_col, y=y_col, color=color, title=f"{x_col} vs {y_col}")

    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("没有数值列，无法绘图。")

# ---------- 下载 ----------
st.subheader("4️⃣ 导出筛选结果")
st.download_button(
    "⬇️ 下载筛选后的 CSV",
    data=filtered.to_csv(index=False).encode("utf-8-sig"),
    file_name="filtered.csv",
    mime="text/csv",
)