import pandas as pd
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from xgboost import XGBClassifier

DATA_PATH = "data/processed/features.csv"
MODEL_PATH = "models/xgboost_model.pkl"


def train():
    df = pd.read_csv(DATA_PATH)

    X = df[[
        "home_form",
        "away_form",
        "home_avg_goals_for",
        "away_avg_goals_for",
        "home_avg_goals_against",
        "away_avg_goals_against",
        "form_diff",
        "attack_diff",
        "defense_diff",
        "is_neutral"
    ]]

    y = df["result"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    model = XGBClassifier(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=4,
    eval_metric="mlogloss",
    tree_method="hist",
    device="cuda"
)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds))

    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("Saved model:", MODEL_PATH)


if __name__ == "__main__":
    train()