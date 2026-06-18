import pandas as pd
import numpy as np

RESULTS_PATH = "data/raw/results.csv"
WC_MATCHES_PATH = "data/raw/WorldCupMatches.csv"


def normalize_team_name(name):
    if pd.isna(name):
        return ""

    mapping = {
        "USA": "United States",
        "Korea Republic": "South Korea",
        "IR Iran": "Iran",
        "Côte d'Ivoire": "Ivory Coast",
        "Czech Republic": "Czechia",
        "Türkiye": "Turkey",
    }

    name = str(name).strip()
    return mapping.get(name, name)


def calculate_team_strength():
    df = pd.read_csv(RESULTS_PATH)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

    df["home_team"] = df["home_team"].apply(normalize_team_name)
    df["away_team"] = df["away_team"].apply(normalize_team_name)

    recent_df = df[df["date"] >= "2018-01-01"].copy()

    stats = {}

    def add_team(team):
        if team not in stats:
            stats[team] = {
                "matches": 0,
                "wins": 0,
                "draws": 0,
                "goals_for": 0,
                "goals_against": 0,
                "recent_matches": 0,
                "recent_wins": 0,
                "recent_goals_for": 0,
                "recent_goals_against": 0,
                "wc_bonus": 0,
            }

    for _, row in df.iterrows():
        home = row["home_team"]
        away = row["away_team"]

        add_team(home)
        add_team(away)

        hs = row["home_score"]
        as_ = row["away_score"]

        stats[home]["matches"] += 1
        stats[away]["matches"] += 1

        stats[home]["goals_for"] += hs
        stats[home]["goals_against"] += as_

        stats[away]["goals_for"] += as_
        stats[away]["goals_against"] += hs

        if hs > as_:
            stats[home]["wins"] += 1
        elif as_ > hs:
            stats[away]["wins"] += 1
        else:
            stats[home]["draws"] += 1
            stats[away]["draws"] += 1

    for _, row in recent_df.iterrows():
        home = row["home_team"]
        away = row["away_team"]

        add_team(home)
        add_team(away)

        hs = row["home_score"]
        as_ = row["away_score"]

        stats[home]["recent_matches"] += 1
        stats[away]["recent_matches"] += 1

        stats[home]["recent_goals_for"] += hs
        stats[home]["recent_goals_against"] += as_

        stats[away]["recent_goals_for"] += as_
        stats[away]["recent_goals_against"] += hs

        if hs > as_:
            stats[home]["recent_wins"] += 1
        elif as_ > hs:
            stats[away]["recent_wins"] += 1

    try:
        wc = pd.read_csv(WC_MATCHES_PATH)

        home_col = "Home Team Name"
        away_col = "Away Team Name"
        home_goals = "Home Team Goals"
        away_goals = "Away Team Goals"

        for _, row in wc.iterrows():
            home = normalize_team_name(row.get(home_col))
            away = normalize_team_name(row.get(away_col))

            add_team(home)
            add_team(away)

            hg = row.get(home_goals, 0)
            ag = row.get(away_goals, 0)

            stats[home]["wc_bonus"] += 1
            stats[away]["wc_bonus"] += 1

            if hg > ag:
                stats[home]["wc_bonus"] += 2
            elif ag > hg:
                stats[away]["wc_bonus"] += 2
            else:
                stats[home]["wc_bonus"] += 1
                stats[away]["wc_bonus"] += 1

    except Exception:
        pass

    rows = []

    for team, s in stats.items():
        if s["matches"] == 0:
            continue

        win_rate = s["wins"] / s["matches"]
        goal_diff_per_match = (
            s["goals_for"] - s["goals_against"]
        ) / s["matches"]

        if s["recent_matches"] > 0:
            recent_win_rate = s["recent_wins"] / s["recent_matches"]
            recent_goal_diff = (
                s["recent_goals_for"] - s["recent_goals_against"]
            ) / s["recent_matches"]
        else:
            recent_win_rate = win_rate
            recent_goal_diff = goal_diff_per_match

        raw_strength = (
            0.35 * win_rate +
            0.35 * recent_win_rate +
            0.15 * goal_diff_per_match +
            0.15 * recent_goal_diff +
            0.01 * s["wc_bonus"]
        )

        rows.append({
            "team": team,
            "strength": raw_strength
        })

    strength_df = pd.DataFrame(rows)

    min_s = strength_df["strength"].min()
    max_s = strength_df["strength"].max()

    strength_df["strength"] = (
        (strength_df["strength"] - min_s) /
        (max_s - min_s)
    )

    return dict(zip(strength_df["team"], strength_df["strength"]))


if __name__ == "__main__":
    strengths = calculate_team_strength()
    top = sorted(strengths.items(), key=lambda x: x[1], reverse=True)[:20]

    for team, strength in top:
        print(team, round(strength, 3))