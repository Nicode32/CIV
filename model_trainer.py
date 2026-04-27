import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib

def train_model():
    df = pd.read_csv('threat_data.csv')
    le_v, le_r, le_t = LabelEncoder(), LabelEncoder(), LabelEncoder()

    X = pd.DataFrame({
        'v_n': le_v.fit_transform(df['vulnerability']),
        'r_n': le_r.fit_transform(df['target_role'])
    })
    y = le_t.fit_transform(df['successful_trigger'])

    model = RandomForestClassifier(n_estimators=100)
    model.fit(X.values, y)
    
    joblib.dump((model, le_v, le_r, le_t), 'civ_ml_model.pkl')

if __name__ == "__main__":
    train_model()