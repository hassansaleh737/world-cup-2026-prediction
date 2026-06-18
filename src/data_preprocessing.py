import pandas as pd
import os

RAW_PATH = "data/raw/results.csv"
OUTPUT_PATH = "data/processed/matches_clean.csv"


def preprocess_results():
    df = pd.read_csv(RAW_PATH)

    df["date"] = pd.to_datetime(df["date"])

    df = df.dropna(subset=[
        "home_team",
        "away_team",
        "home_score",
        "away_score"
    ])

    df["goal_diff"] = df["home_score"] - df["away_score"]

    df["result"] = df["goal_diff"].apply(
        lambda x: 2 if x > 0 else 1 if x == 0 else 0
    )

    df["is_neutral"] = df["neutral"].astype(int)

    df = df[[
        "date",
        "home_team",
        "away_team",
        "home_score",
        "away_score",
        "tournament",
        "city",
        "country",
        "is_neutral",
        "goal_diff",
        "result"
    ]]

    os.makedirs("data/processed", exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)

    print("Saved:", OUTPUT_PATH)


if __name__ == "__main__":
    preprocess_results()