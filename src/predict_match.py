import pandas as pd
import joblib

MODEL_PATH = "models/xgboost_model.pkl"
DATA_PATH = "data/processed/matches_clean.csv"

FEATURE_COLUMNS = [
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
]


class MatchPredictor:
    def __init__(self):
        self.model = joblib.load(MODEL_PATH)
        self.df = pd.read_csv(DATA_PATH)
        self.df["date"] = pd.to_datetime(self.df["date"])
        self.df = self.df.sort_values("date")

        self.team_stats = {}
        self._build_team_stats()
    
    def _build_team_stats(self):
        for _, row in self.df.iterrows():
            home = row["home_team"]
            away = row["away_team"]
            home_score = row["home_score"]
            away_score = row["away_score"]

            for team in [home, away]:
                if team not in self.team_stats:
                    self.team_stats[team] = {
                        "matches": 0,
                        "wins": 0,
                        "goals_for": 0,
                        "goals_against": 0
                    }

            self.team_stats[home]["matches"] += 1
            self.team_stats[home]["goals_for"] += home_score
            self.team_stats[home]["goals_against"] += away_score
            if home_score > away_score:
                self.team_stats[home]["wins"] += 1

            self.team_stats[away]["matches"] += 1
            self.team_stats[away]["goals_for"] += away_score
            self.team_stats[away]["goals_against"] += home_score
            if away_score > home_score:
                self.team_stats[away]["wins"] += 1

    def predict_neutral_match(self, team_a, team_b):
    
        if team_a == team_b:
            return {
                "Team A Win": 50.0,
                "Draw": 0.0,
                "Team B Win": 50.0
            }

        pred_ab = self.predict_match(team_a, team_b)
        pred_ba = self.predict_match(team_b, team_a)

        team_a_win = (
            pred_ab["Home Win"] +
            pred_ba["Away Win"]
        ) / 2

        team_b_win = (
            pred_ab["Away Win"] +
            pred_ba["Home Win"]
        ) / 2

        draw = (
            pred_ab["Draw"] +
            pred_ba["Draw"]
        ) / 2

        total = team_a_win + draw + team_b_win

        return {
            "Team A Win": round(team_a_win / total * 100, 2),
            "Draw": round(draw / total * 100, 2),
            "Team B Win": round(team_b_win / total * 100, 2)
        }
    def _get_stats(self, team):
        if team not in self.team_stats or self.team_stats[team]["matches"] == 0:
            return 0, 0, 0

        stats = self.team_stats[team]

        form = stats["wins"] / stats["matches"]
        avg_gf = stats["goals_for"] / stats["matches"]
        avg_ga = stats["goals_against"] / stats["matches"]

        return form, avg_gf, avg_ga

    def predict_match(self, home_team, away_team, is_neutral=1):
        home_form, home_gf, home_ga = self._get_stats(home_team)
        away_form, away_gf, away_ga = self._get_stats(away_team)

        X = pd.DataFrame([{
            "home_form": home_form,
            "away_form": away_form,
            "home_avg_goals_for": home_gf,
            "away_avg_goals_for": away_gf,
            "home_avg_goals_against": home_ga,
            "away_avg_goals_against": away_ga,
            "form_diff": home_form - away_form,
            "attack_diff": home_gf - away_gf,
            "defense_diff": home_ga - away_ga,
            "is_neutral": is_neutral
        }])[FEATURE_COLUMNS]
        if home_team == away_team:
          return {
        "Away Win": 50.0,
        "Draw": 0.0,
        "Home Win": 50.0
    }
        probs = self.model.predict_proba(X)[0]

        return {
            "Away Win": round(float(probs[0] * 100), 2),
            "Draw": round(float(probs[1] * 100), 2),
            "Home Win": round(float(probs[2] * 100), 2)
        }


if __name__ == "__main__":
    predictor = MatchPredictor()
    result = predictor.predict_match("Argentina", "France")
    print(result)