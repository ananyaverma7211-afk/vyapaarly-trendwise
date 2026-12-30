import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Vyapaarly TrendWise", page_icon="👟", layout="wide")
ROOT = Path(__file__).parent
DATA = ROOT / "data"
MAX_GAP = 10  # percent: flag products priced further than this above online

st.title("Vyapaarly TrendWise")
st.caption("Local fashion retail price and demand insights — footwear pilot")
st.info("This tool analyses only the shop data entered by you. It does not fetch live trends or online prices. Verify product/model/size matches before comparing prices.")

PRICE_FILE = DATA / "data.csv"
ENQUIRY_FILE = DATA / "customer_enquiries.csv"
LOST_FILE = DATA / "lost_sales.csv"

def load_csv(path, required):
    if not path.exists() or path.stat().st_size == 0:
        return pd.DataFrame(columns=required)
    try:
        df = pd.read_csv(path)
        for col in required:
            if col not in df.columns:
                df[col] = pd.NA
        return df
    except Exception as exc:
        st.error(f"Could not read {path.name}: {exc}")
        return pd.DataFrame(columns=required)

price_cols = ["product_id","product_name","category","brand","model","size","purchase_cost","local_price","online_price","online_platform","observed_date","enquiries","units_sold","notes"]
enquiry_cols = ["date","product_id","product_name","enquiry_count","purchase_count","notes"]
lost_cols = ["date","product_id","product_name","reason","count","notes"]

prices = load_csv(PRICE_FILE, price_cols)
enquiries = load_csv(ENQUIRY_FILE, enquiry_cols)
lost = load_csv(LOST_FILE, lost_cols)

st.sidebar.header("Data files")
st.sidebar.write("Edit the CSV files in the `data` folder, then refresh this page.")
st.sidebar.download_button("Download data.csv template", pd.DataFrame(columns=price_cols).to_csv(index=False), "data_template.csv", "text/csv")
st.sidebar.download_button("Download enquiry CSV template", pd.DataFrame(columns=enquiry_cols).to_csv(index=False), "customer_enquiries_template.csv", "text/csv")
st.sidebar.download_button("Download lost-sales CSV template", pd.DataFrame(columns=lost_cols).to_csv(index=False), "lost_sales_template.csv", "text/csv")

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Price comparison", "Demand insights", "Data quality"])

with tab1:
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Products recorded", len(prices.dropna(subset=["product_name"])))
    c2.metric("Total enquiries", int(pd.to_numeric(prices["enquiries"], errors="coerce").fillna(0).sum()))
    c3.metric("Units sold", int(pd.to_numeric(prices["units_sold"], errors="coerce").fillna(0).sum()))
    c4.metric("Lost-sale records", len(lost.dropna(subset=["product_name"])))
    st.subheader("What this dashboard can tell the shopkeeper")
    st.markdown("- Which recorded products have a higher/lower local price than an observed online price.\n- Which products have more recorded enquiries than purchases.\n- Which lost-sale reasons appear in the shop's records.\n- Which products may deserve a closer look before restocking or changing prices.")
    if prices.empty:
        st.warning("No real shop data has been added yet. Add at least 20 genuine product records to data/data.csv. Do not use invented or sample figures for your submission.")
    else:
        st.subheader("Recorded product data")
        st.dataframe(prices, use_container_width=True)

with tab2:
    st.subheader("Local vs observed online price")
    if prices.empty or not {"local_price","online_price"}.issubset(prices.columns):
        st.warning("Add product price records to see comparisons.")
    else:
        p = prices.copy()
        p["local_price"] = pd.to_numeric(p["local_price"], errors="coerce")
        p["online_price"] = pd.to_numeric(p["online_price"], errors="coerce")
        p["purchase_cost"] = pd.to_numeric(p["purchase_cost"], errors="coerce")
        p = p.dropna(subset=["local_price","online_price"])
        if p.empty:
            st.warning("No valid local/online price pairs yet.")
        else:
            p["difference_inr"] = p["local_price"] - p["online_price"]
            p["difference_percent_vs_online"] = (p["difference_inr"] / p["online_price"].replace(0, pd.NA)) * 100
            p["cost_floor_check"] = p.apply(lambda r: "Below cost" if pd.notna(r["purchase_cost"]) and r["local_price"] < r["purchase_cost"] else "At/above cost or cost missing", axis=1)
            max_gap = st.number_input("Flag if local price is above online by more than (%)", 0, 500, MAX_GAP)
            p["gap_flag"] = p["difference_percent_vs_online"].apply(lambda g: "Above limit" if pd.notna(g) and round(g) > max_gap else "Within limit")
            st.dataframe(p[["product_name","brand","model","size","local_price","online_price","online_platform","difference_inr","difference_percent_vs_online","gap_flag","cost_floor_check"]], use_container_width=True)
            st.caption("Positive difference means local price is higher. Negative means local price is lower. This is a comparison, not an automatic price recommendation.")
            st.download_button("Download comparison report", p.to_csv(index=False), "price_comparison_report.csv", "text/csv")

with tab3:
    st.subheader("Customer demand signals")
    if not enquiries.empty:
        for col in ["enquiry_count","purchase_count"]:
            enquiries[col] = pd.to_numeric(enquiries[col], errors="coerce").fillna(0)
        summary = enquiries.groupby("product_name", dropna=False)[["enquiry_count","purchase_count"]].sum().reset_index()
        summary["enquiries_not_converted"] = (summary["enquiry_count"] - summary["purchase_count"]).clip(lower=0)
        st.dataframe(summary.sort_values("enquiry_count", ascending=False), use_container_width=True)
        st.bar_chart(summary.set_index("product_name")[["enquiry_count","purchase_count"]])
    else:
        st.info("Add genuine enquiry and purchase counts to data/customer_enquiries.csv to see demand signals.")
    if not lost.empty:
        st.subheader("Recorded reasons for lost sales")
        lost["count"] = pd.to_numeric(lost["count"], errors="coerce").fillna(0)
        reasons = lost.groupby("reason")["count"].sum().sort_values(ascending=False)
        st.bar_chart(reasons)
        st.dataframe(reasons.rename("recorded_count").reset_index(), use_container_width=True)
    else:
        st.info("Add actual lost-sale reasons to data/lost_sales.csv. Do not guess why customers did not buy.")

with tab4:
    st.subheader("Basic data checks")
    if prices.empty:
        st.info("No product data loaded.")
    else:
        checks = []
        for col in ["product_name","category","brand","model","local_price","online_price","observed_date"]:
            missing = int(prices[col].isna().sum()) if col in prices else len(prices)
            checks.append({"field":col,"missing_values":missing})
        st.dataframe(pd.DataFrame(checks), use_container_width=True)
        numeric_cols = ["purchase_cost","local_price","online_price","enquiries","units_sold"]
        for col in numeric_cols:
            vals = pd.to_numeric(prices[col], errors="coerce")
            bad = int(vals.isna().sum())
            if bad:
                st.warning(f"{col}: {bad} blank or non-numeric value(s). Check these rows.")
        if "local_price" in prices and (pd.to_numeric(prices["local_price"], errors="coerce") < 0).any():
            st.error("Negative local price found. Correct the affected row.")
    st.caption("For a fair online comparison, record the same brand, model, size, condition and date. Note delivery fees and discounts.")

st.divider()
st.caption("Assignment prototype. Insights are descriptive and depend on the quality and size of the shop's own records.")
