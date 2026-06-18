import pandas as pd
import os

INPUT_PATH = "data/processed/matches_clean.csv"
OUTPUT_PATH = "data/processed/features.csv"


def create_features():
    df = pd.read_csv(INPUT_PATH)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    team_stats = {}
    rows = []

    def get_stats(team):
        if team not in team_stats:
            team_stats[team] = {
                "matches": 0,
                "wins": 0,
                "goals_for": 0,
                "goals_against": 0
            }

        stats = team_stats[team]

        if stats["matches"] == 0:
            return 0, 0, 0

        form = stats["wins"] / stats["matches"]
        avg_gf = stats["goals_for"] / stats["matches"]
        avg_ga = stats["goals_against"] / stats["matches"]

        return form, avg_gf, avg_ga

    for _, row in df.iterrows():
        home = row["home_team"]
        away = row["away_team"]

        home_form, home_gf, home_ga = get_stats(home)
        away_form, away_gf, away_ga = get_stats(away)

        rows.append({
            "date": row["date"],
            "home_team": home,
            "away_team": away,
            "home_form": home_form,
            "away_form": away_form,
            "home_avg_goals_for": home_gf,
            "away_avg_goals_for": away_gf,
            "home_avg_goals_against": home_ga,
            "away_avg_goals_against": away_ga,
            "form_diff": home_form - away_form,
            "attack_diff": home_gf - away_gf,
            "defense_diff": home_ga - away_ga,
            "is_neutral": row["is_neutral"],
            "result": row["result"]
        })

        home_score = row["home_score"]
        away_score = row["away_score"]

        if home not in team_stats:
            team_stats[home] = {"matches": 0, "wins": 0, "goals_for": 0, "goals_against": 0}

        if away not in team_stats:
            team_stats[away] = {"matches": 0, "wins": 0, "goals_for": 0, "goals_against": 0}

        team_stats[home]["matches"] += 1
        team_stats[home]["goals_for"] += home_score
        team_stats[home]["goals_against"] += away_score
        if home_score > away_score:
            team_stats[home]["wins"] += 1

        team_stats[away]["matches"] += 1
        team_stats[away]["goals_for"] += away_score
        team_stats[away]["goals_against"] += home_score
        if away_score > home_score:
            team_stats[away]["wins"] += 1

    features = pd.DataFrame(rows)

    os.makedirs("data/processed", exist_ok=True)
    features.to_csv(OUTPUT_PATH, index=False)

    print("Saved:", OUTPUT_PATH)


if __name__ == "__main__":
    create_features()