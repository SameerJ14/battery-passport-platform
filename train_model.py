import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib

np.random.seed(42)

def generate_churn_data(num_records=1000):
    tenure = np.random.randint(1, 72, size=num_records)
    monthly_charges = np.random.uniform(20.0, 120.0, size=num_records)
    total_charges = tenure * monthly_charges + np.random.normal(0, 50, size=num_records)
    total_charges = np.maximum(total_charges, monthly_charges)
    
    contract_type = np.random.choice(["Month-to-month", "One year", "Two year"], size=num_records, p=[0.55, 0.25, 0.20])
    payment_method = np.random.choice(["Electronic check", "Mailed check", "Bank transfer", "Credit card"], size=num_records)
    tech_support = np.random.choice(["Yes", "No"], size=num_records, p=[0.3, 0.7])
    
    churn_prob = 0.2
    churn_prob += np.where(contract_type == "Month-to-month", 0.25, -0.1)
    churn_prob += np.where(tech_support == "No", 0.15, -0.05)
    churn_prob += np.where(tenure < 12, 0.2, -0.1)
    churn_prob = np.clip(churn_prob, 0.05, 0.95)
    
    churn = np.random.binomial(1, churn_prob)
    
    return pd.DataFrame({
        "Tenure_Months": tenure,
        "Monthly_Charges": np.round(monthly_charges, 2),
        "Total_Charges": np.round(total_charges, 2),
        "Contract": contract_type,
        "Payment_Method": payment_method,
        "Tech_Support": tech_support,
        "Churn": churn
    })

def train_and_save():
    df = generate_churn_data()
    df.to_csv("customer_churn_data.csv", index=False)
    
    df_encoded = pd.get_dummies(df, columns=["Contract", "Payment_Method", "Tech_Support"], drop_first=True)
    X = df_encoded.drop("Churn", axis=1)
    y = df_encoded["Churn"]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    joblib.dump(model, "churn_model.pkl")
    joblib.dump(X_train.columns.tolist(), "model_columns.pkl")
    print("✅ Model trained & saved successfully: 'churn_model.pkl'")

if __name__ == "__main__":
    train_and_save()