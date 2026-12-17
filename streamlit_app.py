"""Interactive Streamlit edition of Retail Returns Lab."""
import streamlit as st
from build import generate, clean

st.set_page_config(page_title="Retail Returns Lab", page_icon="📦", layout="wide")


@st.cache_data
def dataset():
    orders, _ = clean(generate())
    orders["month"] = orders.date.str[:7]
    orders["delivery"] = (orders.delay > 0).map({True: "Late", False: "On time"})
    return orders


fields = ["region", "category", "channel", "month", "delivery"]


def reset():
    for field in fields:
        st.session_state[field] = "All"
    st.session_state["discount"] = 20


orders = dataset()
subset = orders
with st.sidebar:
    st.header("Explore orders")
    st.button("Reset filters and costs", on_click=reset)
    for field in fields:
        option = st.selectbox(field.title(), ["All"] + sorted(orders[field].unique()), key=field)
        if option != "All":
            subset = subset[subset[field] == option]
    st.markdown("[GitHub repository](https://github.com/abhi04shek1207/Data_Analytics_Sales)")

st.caption("RETAIL RETURNS LAB   /   2025   /   SYNTHETIC DATA")
st.title("Returns and retained revenue")
st.caption("Retained revenue is billed value less refunds and return handling. It excludes product costs, taxes and outbound freight.")
if subset.empty:
    st.info("No orders match this combination. Reset the filters to see all orders.")
    st.stop()

returned = subset[subset.refund > 0]
net = int(subset.retained.sum())
metrics = {
    "Orders": f"{len(subset):,}",
    "Returns": f"{len(returned):,}",
    "Return rate": f"{len(returned)/len(subset):.2%}",
    "Refunds (INR)": f"{returned.refund.sum():,}",
    "Retained (INR)": f"{net:,}",
}
for col, (label, value) in zip(st.columns(5), metrics.items()):
    col.metric(label, value, border=True)

left, right = st.columns(2)
with left:
    st.subheader("Refunds and handling · INR")
    st.bar_chart(subset.groupby("category")[["refund", "handling"]].sum(),
                 color=["#137A70", "#DD794A"], height=260)
    st.subheader("Monthly retained revenue · INR")
    st.bar_chart(subset.groupby("month").retained.sum(), color="#137A70", height=260)
with right:
    st.subheader("Return rate by delivery · %")
    rates = subset.refund.gt(0).groupby(subset.delivery).mean().mul(100)
    st.bar_chart(rates.rename("Return rate (%)"), color="#C75A30", height=220)
    if len(rates) == 2:
        st.caption(f"Late minus on-time return rate is {rates['Late'] - rates['On time']:.2f} percentage points.")
    else:
        st.caption("Select all delivery statuses to compare rates.")
    st.subheader("Returned orders by reason")
    if returned.empty:
        st.info("No returns in this selection.")
    else:
        st.bar_chart(returned.reason.value_counts(), color="#C75A30", height=260)

with st.container(border=True):
    st.subheader("What if handling costs fell?")
    pct = st.slider("Cost reduction (%)", 0, 100, 20, key="discount")
    savings = int(subset.handling.sum()) * pct / 100
    st.write(f"At unchanged volume and refunds, savings of **INR {savings:,.2f}** would raise retained revenue to **INR {net+savings:,.2f}**.")

st.subheader("Filtered orders")
view = subset.drop(columns=["month", "delivery"])
st.download_button("Download filtered CSV", view.to_csv(index=False).encode(), "orders.csv", "text/csv")
st.dataframe(view, hide_index=True)
