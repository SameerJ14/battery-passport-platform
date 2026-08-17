"""
dashboard.py

The web app - two tabs:
1. Single Battery Lookup - look up one battery's full passport + compliance
2. Fleet Overview - aggregate charts across all 300 batteries

Run this file with: streamlit run dashboard.py
"""

import json
import pandas as pd
import streamlit as st

from compliance_checker import check_recycled_content, THRESHOLDS_2031, is_fully_compliant
from carbon_footprint_checker import classify_footprint
from state_of_health_checker import classify_lifecycle_status
from fleet_summary import build_fleet_summary

st.set_page_config(page_title="Battery Passport Platform", layout="wide")


@st.cache_data
def load_data():
    with open("../data/battery_passports.json", "r") as f:
        return json.load(f)


all_batteries = load_data()
battery_ids = [b["identity"]["battery_id"] for b in all_batteries]

st.title("🔋 Battery Passport & Circular Economy Platform")
st.caption("EU Battery Regulation (2023/1542) compliant digital passport lookup")

tab1, tab2 = st.tabs(["Single Battery Lookup", "Fleet Overview"])

# ============================================================
# TAB 1: Single Battery Lookup (same as before)
# ============================================================
with tab1:
    selected_id = st.selectbox("Select a Battery ID", battery_ids)
    battery = next(b for b in all_batteries if b["identity"]["battery_id"] == selected_id)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Identity")
        st.json(battery["identity"])
        st.subheader("Technical Specs")
        st.json(battery["technical_specs"])

    with col2:
        st.subheader("Sustainability")
        st.json(battery["sustainability"])
        st.subheader("Lifecycle")
        st.json(battery["lifecycle"])

    st.divider()
    st.header("Compliance Checks")
    check_col1, check_col2, check_col3 = st.columns(3)

    with check_col1:
        st.subheader("Recycled Content (2031)")
        recycled_result = check_recycled_content(battery, THRESHOLDS_2031)
        compliant = is_fully_compliant({"2031_thresholds": recycled_result})
        if compliant:
            st.success("Compliant")
        else:
            st.error("Non-compliant")
        st.json(recycled_result)

    with check_col2:
        st.subheader("Carbon Footprint Class")
        footprint = battery["sustainability"]["carbon_footprint_kgCO2_per_kWh"]
        performance_class = classify_footprint(footprint)
        st.metric("kg CO2 / kWh", footprint)
        st.info(performance_class)

    with check_col3:
        st.subheader("Lifecycle Status")
        soh = battery["lifecycle"]["state_of_health_pct"]
        second_life_flag = battery["lifecycle"]["second_life_suitable"]
        recommendation = classify_lifecycle_status(soh, second_life_flag)
        st.metric("State of Health", f"{soh}%")
        st.info(recommendation)

# ============================================================
# TAB 2: Fleet Overview - the new part
# ============================================================
with tab2:
    summary = build_fleet_summary("../data/battery_passports.json")

    st.header("Fleet-Wide Summary")

    # Top-line numbers, shown as big metric boxes
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Batteries", summary["total_batteries"])
    m2.metric(
        "Recycled Content Compliant (2031)",
        f"{summary['recycled_content_compliant']} / {summary['total_batteries']}",
        f"{summary['recycled_content_compliant_pct']}%",
    )
    m3.metric("Chemistries in Fleet", len(summary["chemistry_breakdown"]))

    st.divider()

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Carbon Footprint Class Distribution")
        # Turn the dict {"A - Low footprint": 52, ...} into a small table
        # pandas can plot directly - a DataFrame is basically a spreadsheet
        # held in memory.
        carbon_df = pd.DataFrame(
            list(summary["carbon_footprint_classes"].items()),
            columns=["Class", "Count"],
        ).set_index("Class")
        st.bar_chart(carbon_df)

    with chart_col2:
        st.subheader("Chemistry Breakdown")
        chem_df = pd.DataFrame(
            list(summary["chemistry_breakdown"].items()),
            columns=["Chemistry", "Count"],
        ).set_index("Chemistry")
        st.bar_chart(chem_df)

    st.subheader("Lifecycle Status Breakdown")
    lifecycle_df = pd.DataFrame(
        list(summary["lifecycle_status_breakdown"].items()),
        columns=["Status", "Count"],
    ).set_index("Status")
    st.bar_chart(lifecycle_df)