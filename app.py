import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px

st.set_page_config(page_title="Customer Churn Analytics", page_icon="🔮", layout="wide")

st.title("🔮 Customer Churn & Retention Analytics Platform")
st.markdown("Predict customer churn risks and visualize key retention drivers using Random Forest Machine Learning.")

# Load Model & Columns
try:
    model = joblib.load("churn_model.pkl")
    model_columns = joblib.load("model_columns.pkl")
    df = pd.read_csv("customer_churn_data.csv")
except Exception as e:
    st.error(f"Error loading files: {e}")
    st.stop()

# Sidebar - Live Predictor Input
st.sidebar.header("🎯 Single Customer Risk Predictor")

tenure = st.sidebar.slider("Tenure (Months)", 1, 72, 12)
monthly_charges = st.sidebar.slider("Monthly Charges ($)", 20.0, 120.0, 65.0)
total_charges = tenure * monthly_charges

contract = st.sidebar.selectbox("Contract Type", ["Month-to-month", "One year", "Two year"])
payment = st.sidebar.selectbox("Payment Method", ["Electronic check", "Mailed check", "Bank transfer", "Credit card"])
tech_support = st.sidebar.selectbox("Tech Support", ["Yes", "No"])

# Predict Button
if st.sidebar.button("Predict Churn Risk", type="primary"):
    input_dict = {
        "Tenure_Months": tenure,
        "Monthly_Charges": monthly_charges,
        "Total_Charges": total_charges,
        "Contract_One year": 1 if contract == "One year" else 0,
        "Contract_Two year": 1 if contract == "Two year" else 0,
        "Payment_Method_Credit card": 1 if payment == "Credit card" else 0,
        "Payment_Method_Electronic check": 1 if payment == "Electronic check" else 0,
        "Payment_Method_Mailed check": 1 if payment == "Mailed check" else 0,
        "Tech_Support_Yes": 1 if tech_support == "Yes" else 0
    }
    
    input_df = pd.DataFrame([input_dict]).reindex(columns=model_columns, fill_value=0)
    churn_prob = model.predict_proba(input_df)[0][1] * 100
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("Prediction Result:")
    if churn_prob > 50:
        st.sidebar.error(f"🚨 High Risk: {churn_prob:.1f}% Churn Probability")
    else:
        st.sidebar.success(f"✅ Low Risk: {churn_prob:.1f}% Churn Probability")

# Executive KPIs
col1, col2, col3, col4 = st.columns(4)
total_cust = len(df)
churned_cust = int(df['Churn'].sum())
churn_rate = (churned_cust / total_cust) * 100
avg_rev = df['Monthly_Charges'].mean()

col1.metric("Total Customers", f"{total_cust:,}")
col2.metric("Churned Customers", f"{churned_cust:,}")
col3.metric("Churn Rate", f"{churn_rate:.1f}%")
col4.metric("Avg Monthly Revenue", f"${avg_rev:.2f}")

st.markdown("---")

# Visualizations
c1, c2 = st.columns(2)

with c1:
    st.subheader("📊 Churn Rate by Contract Type")
    contract_churn = df.groupby('Contract')['Churn'].mean().reset_index()
    contract_churn['Churn Rate (%)'] = contract_churn['Churn'] * 100
    fig1 = px.bar(contract_churn, x='Contract', y='Churn Rate (%)', color='Contract', text_auto='.1f')
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    st.subheader("💡 Tenure vs Monthly Charges vs Churn")
    fig2 = px.scatter(df, x='Tenure_Months', y='Monthly_Charges', color=df['Churn'].astype(str),
                      color_discrete_map={'0': '#00CC96', '1': '#EF553B'},
                      labels={'color': 'Churned (1=Yes)'})
    st.plotly_chart(fig2, use_container_width=True)