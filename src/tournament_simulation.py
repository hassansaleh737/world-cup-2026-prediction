# import random
# import os
# import pandas as pd
# import numpy as np
# from collections import Counter

# from src.predict_match import MatchPredictor

# TEAMS_PATH = "data/external/worldcup_teams.csv"
# ELO_PATH = "data/external/elo_ratings.csv"
# OUTPUT_PATH = "outputs/worldcup_2026_probabilities.csv"

# prediction_cache = {}


# def normalize_team_name(name):
#     mapping = {
#         "USA": "United States",
#         "Korea Republic": "South Korea",
#         "IR Iran": "Iran",
#         "Côte d'Ivoire": "Ivory Coast",
#         "Cote d'Ivoire": "Ivory Coast",
#         "Czech Republic": "Czechia",
#         "Türkiye": "Turkey",
#         "Bosnia-Herzegovina": "Bosnia and Herzegovina",
#         "DR Congo": "DR Congo",
#         "Congo DR": "DR Congo",
#     }

#     name = str(name).strip()
#     return mapping.get(name, name)


# def load_worldcup_teams():
#     df = pd.read_csv(TEAMS_PATH)
#     df["team"] = df["team"].apply(normalize_team_name)
#     return df["team"].dropna().tolist()


# def load_elo_strengths():
#     df = pd.read_csv("data/external/current_elo.csv")

#     df["team"] = df["team"].apply(normalize_team_name)
#     df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
#     df = df.dropna(subset=["team", "rating"])

#     min_elo = df["rating"].min()
#     max_elo = df["rating"].max()

#     df["strength"] = (df["rating"] - min_elo) / (max_elo - min_elo)

#     return dict(zip(df["team"], df["strength"]))

# def create_groups(teams):
#     groups = {}

#     for i in range(12):
#         group_name = chr(ord("A") + i)
#         groups[group_name] = teams[i * 4:(i + 1) * 4]

#     return groups


# def safe_number(value, default=0.45):
#     try:
#         value = float(value)
#         if np.isfinite(value):
#             return value
#         return default
#     except Exception:
#         return default


# def get_strength(team, strengths):
#     team = normalize_team_name(team)
#     return safe_number(strengths.get(team, 0.45), 0.45)


# def safe_weights(weights):
#     cleaned = []

#     for w in weights:
#         w = safe_number(w, 0)
#         if w < 0:
#             w = 0
#         cleaned.append(w)

#     total = sum(cleaned)

#     if not np.isfinite(total) or total <= 0:
#         return [33.33, 33.34, 33.33]

#     return cleaned


# def adjust_probs_with_strength(team_a, team_b, probs, strengths):
#     strength_a = get_strength(team_a, strengths)
#     strength_b = get_strength(team_b, strengths)

#     diff = strength_a - strength_b

#     strength_home_win = 1 / (1 + np.exp(-4 * diff))
#     strength_away_win = 1 - strength_home_win

#     model_home = safe_number(probs.get("Home Win", 33.33), 33.33) / 100
#     model_draw = safe_number(probs.get("Draw", 33.34), 33.34) / 100
#     model_away = safe_number(probs.get("Away Win", 33.33), 33.33) / 100

#     final_home = 0.40 * model_home + 0.60 * strength_home_win
#     final_away = 0.40 * model_away + 0.60 * strength_away_win
#     final_draw = model_draw * 0.55

#     weights = safe_weights([final_home, final_draw, final_away])
#     total = sum(weights)

#     return {
#         "Home Win": weights[0] / total * 100,
#         "Draw": weights[1] / total * 100,
#         "Away Win": weights[2] / total * 100
#     }


# def predict_game(team_a, team_b, predictor, strengths):
#     key = tuple(sorted([team_a, team_b]))

#     if key not in prediction_cache:
#         neutral = predictor.predict_neutral_match(team_a, team_b)

#         probs = {
#     "Home Win": neutral["Team A Win"],
#     "Draw": neutral["Draw"],
#     "Away Win": neutral["Team B Win"]
# }
#         probs = adjust_probs_with_strength(team_a, team_b, probs, strengths)
#         prediction_cache[key] = probs

#     return prediction_cache[key]


# def group_match_result(team_a, team_b, predictor, strengths):
#     probs = predict_game(team_a, team_b, predictor, strengths)

#     weights = safe_weights([
#         probs.get("Home Win", 33.33),
#         probs.get("Draw", 33.34),
#         probs.get("Away Win", 33.33)
#     ])

#     result = random.choices(
#         ["A", "Draw", "B"],
#         weights=weights
#     )[0]

#     if result == "A":
#         return team_a, team_b, "A"

#     if result == "B":
#         return team_b, team_a, "B"

#     return None, None, "Draw"


# def knockout_winner(team_a, team_b, predictor, strengths):
#     probs = predict_game(team_a, team_b, predictor, strengths)

#     weights = safe_weights([
#         probs.get("Home Win", 33.33),
#         probs.get("Draw", 33.34),
#         probs.get("Away Win", 33.33)
#     ])

#     result = random.choices(
#         ["A", "Draw", "B"],
#         weights=weights
#     )[0]

#     if result == "A":
#         return team_a

#     if result == "B":
#         return team_b

#     strength_a = get_strength(team_a, strengths)
#     strength_b = get_strength(team_b, strengths)

#     total = strength_a + strength_b

#     if total <= 0 or not np.isfinite(total):
#         return random.choice([team_a, team_b])

#     chance_a = strength_a / total

#     return random.choices(
#         [team_a, team_b],
#         weights=safe_weights([chance_a, 1 - chance_a])
#     )[0]


# def simulate_group(group_teams, predictor, strengths):
#     table = {}

#     for team in group_teams:
#         table[team] = {
#             "team": team,
#             "points": 0,
#             "wins": 0,
#             "draws": 0,
#             "losses": 0,
#             "strength": get_strength(team, strengths)
#         }

#     for i in range(len(group_teams)):
#         for j in range(i + 1, len(group_teams)):
#             team_a = group_teams[i]
#             team_b = group_teams[j]

#             winner, loser, result = group_match_result(
#                 team_a,
#                 team_b,
#                 predictor,
#                 strengths
#             )

#             if result == "Draw":
#                 table[team_a]["points"] += 1
#                 table[team_b]["points"] += 1
#                 table[team_a]["draws"] += 1
#                 table[team_b]["draws"] += 1
#             else:
#                 table[winner]["points"] += 3
#                 table[winner]["wins"] += 1
#                 table[loser]["losses"] += 1

#     ranked = sorted(
#         table.values(),
#         key=lambda x: (
#             x["points"],
#             x["wins"],
#             x["strength"]
#         ),
#         reverse=True
#     )

#     return ranked

# def load_fifa_strengths():
#     df = pd.read_csv("data/external/fifa_rankings.csv")

#     df["team"] = df["team"].apply(normalize_team_name)
#     df["points"] = pd.to_numeric(df["points"], errors="coerce")
#     df = df.dropna(subset=["team", "points"])

#     min_points = df["points"].min()
#     max_points = df["points"].max()

#     df["strength"] = (df["points"] - min_points) / (max_points - min_points)

#     return dict(zip(df["team"], df["strength"]))

# def create_knockout_bracket(qualified, strengths):
#     qualified = sorted(
#         qualified,
#         key=lambda team: get_strength(team, strengths),
#         reverse=True
#     )

#     left = qualified[:16]
#     right = qualified[16:]

#     bracket = []

#     for i in range(16):
#         bracket.append(left[i])
#         bracket.append(right[15 - i])

#     return bracket


# def simulate_once(teams, predictor, strengths):
#     groups = create_groups(teams)

#     qualified = []
#     third_places = []

#     for _, group_teams in groups.items():
#         ranked = simulate_group(group_teams, predictor, strengths)

#         qualified.append(ranked[0]["team"])
#         qualified.append(ranked[1]["team"])
#         third_places.append(ranked[2])

#     best_third = sorted(
#         third_places,
#         key=lambda x: (
#             x["points"],
#             x["wins"],
#             x["strength"]
#         ),
#         reverse=True
#     )[:8]

#     qualified.extend([team["team"] for team in best_third])

#     current_round = create_knockout_bracket(
#         qualified,
#         strengths
#     )

#     while len(current_round) > 1:
#         next_round = []

#         for i in range(0, len(current_round), 2):
#             team_a = current_round[i]
#             team_b = current_round[i + 1]

#             winner = knockout_winner(
#                 team_a,
#                 team_b,
#                 predictor,
#                 strengths
#             )

#             next_round.append(winner)

#         current_round = next_round

#     return current_round[0]


# def run_simulation(n=1000, predictor=None):
#     teams = load_worldcup_teams()

#     if len(teams) != 48:
#         raise ValueError("worldcup_teams.csv must contain exactly 48 teams.")

#     if predictor is None:
#         predictor = MatchPredictor()

#     elo_strengths = load_elo_strengths()
#     fifa_strengths = load_fifa_strengths()

#     strengths = {}

#     for team in teams:
#       elo = get_strength(team, elo_strengths)
#       fifa = get_strength(team, fifa_strengths)

#       strengths[team] = 0.35 * elo + 0.65 * fifa

#     prediction_cache.clear()

#     winners = []

#     for _ in range(n):
#         winner = simulate_once(
#             teams,
#             predictor,
#             strengths
#         )
#         winners.append(winner)

#     counts = Counter(winners)

#     results = pd.DataFrame([
#         {
#             "team": team,
#             "wins": counts.get(team, 0),
#             "probability": round((counts.get(team, 0) / n) * 100, 2),
#             "strength": round(get_strength(team, strengths), 3)
#         }
#         for team in teams
#     ])

#     results = results.sort_values(
#         "probability",
#         ascending=False
#     ).reset_index(drop=True)

#     os.makedirs("outputs", exist_ok=True)
#     results.to_csv(OUTPUT_PATH, index=False)

#     return results


# if __name__ == "__main__":
#     df = run_simulation(1000)
#     print(df.head(20))



import random
import os
import pandas as pd
import numpy as np
from collections import Counter

from src.predict_match import MatchPredictor

TEAMS_PATH = "data/external/worldcup_teams.csv"
ELO_PATH = "data/external/current_elo.csv"
FIFA_PATH = "data/external/fifa_rankings.csv"
OUTPUT_PATH = "outputs/worldcup_2026_probabilities.csv"

model_prediction_cache = {}


def normalize_team_name(name):
    mapping = {
        "USA": "United States",
        "Korea Republic": "South Korea",
        "IR Iran": "Iran",
        "Côte d'Ivoire": "Ivory Coast",
        "Cote d'Ivoire": "Ivory Coast",
        "Czech Republic": "Czechia",
        "Türkiye": "Turkey",
        "Bosnia-Herzegovina": "Bosnia and Herzegovina",
        "Congo DR": "DR Congo",
    }
    name = str(name).strip()
    return mapping.get(name, name)


def load_worldcup_teams():
    df = pd.read_csv(TEAMS_PATH)
    df["team"] = df["team"].apply(normalize_team_name)
    return df["team"].dropna().tolist()


def normalize_strength_column(df, value_col):
    min_v = df[value_col].min()
    max_v = df[value_col].max()

    if max_v == min_v:
        df["strength"] = 0.5
    else:
        df["strength"] = (df[value_col] - min_v) / (max_v - min_v)

    return df


def load_elo_strengths():
    df = pd.read_csv(ELO_PATH)
    df["team"] = df["team"].apply(normalize_team_name)
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df = df.dropna(subset=["team", "rating"])

    df = normalize_strength_column(df, "rating")
    return dict(zip(df["team"], df["strength"]))


def load_fifa_strengths():
    df = pd.read_csv(FIFA_PATH)
    df["team"] = df["team"].apply(normalize_team_name)
    df["points"] = pd.to_numeric(df["points"], errors="coerce")
    df = df.dropna(subset=["team", "points"])

    df = normalize_strength_column(df, "points")
    return dict(zip(df["team"], df["strength"]))


def create_groups(teams):
    groups = {}
    for i in range(12):
        group_name = chr(ord("A") + i)
        groups[group_name] = teams[i * 4:(i + 1) * 4]
    return groups


def safe_number(value, default=0.45):
    try:
        value = float(value)
        if np.isfinite(value):
            return value
        return default
    except Exception:
        return default


def get_strength(team, strengths):
    team = normalize_team_name(team)
    return safe_number(strengths.get(team, 0.45), 0.45)

def apply_tournament_form(base_strengths, noise=0.12):
    """
    Adds realistic tournament uncertainty.
    Example: form, injuries, pressure, luck.
    """

    tournament_strengths = {}

    for team, strength in base_strengths.items():
        form_factor = np.random.normal(loc=1.0, scale=noise)
        new_strength = strength * form_factor

        # keep value in safe range
        new_strength = max(0.05, min(new_strength, 1.05))

        tournament_strengths[team] = new_strength

    return tournament_strengths

def safe_weights(weights):
    cleaned = []

    for w in weights:
        w = safe_number(w, 0)
        if w < 0:
            w = 0
        cleaned.append(w)

    total = sum(cleaned)

    if not np.isfinite(total) or total <= 0:
        return [33.33, 33.34, 33.33]

    return cleaned


def adjust_probs_with_strength(team_a, team_b, probs, strengths):
    strength_a = get_strength(team_a, strengths)
    strength_b = get_strength(team_b, strengths)

    diff = strength_a - strength_b

    strength_a_win = 1 / (1 + np.exp(-3 * diff))
    strength_b_win = 1 - strength_a_win

    model_a = safe_number(probs.get("Home Win", 33.33), 33.33) / 100
    model_draw = safe_number(probs.get("Draw", 33.34), 33.34) / 100
    model_b = safe_number(probs.get("Away Win", 33.33), 33.33) / 100

    final_a = 0.65 * model_a + 0.35 * strength_a_win
    final_b = 0.65 * model_b + 0.35 * strength_b_win
    final_draw = model_draw * 0.75

    weights = safe_weights([final_a, final_draw, final_b])
    total = sum(weights)

    return {
        "Home Win": weights[0] / total * 100,
        "Draw": weights[1] / total * 100,
        "Away Win": weights[2] / total * 100,
    }


def predict_game(team_a, team_b, predictor, strengths):
    key = (team_a, team_b)

    # Cache model prediction only
    # Do NOT cache final probability because strengths may change each tournament
    if key not in model_prediction_cache:
        neutral = predictor.predict_neutral_match(team_a, team_b)

        model_prediction_cache[key] = {
            "Home Win": neutral["Team A Win"],
            "Draw": neutral["Draw"],
            "Away Win": neutral["Team B Win"],
        }

    probs = adjust_probs_with_strength(
        team_a,
        team_b,
        model_prediction_cache[key],
        strengths
    )

    return probs


def group_match_result(team_a, team_b, predictor, strengths):
    probs = predict_game(team_a, team_b, predictor, strengths)

    weights = safe_weights([
        probs.get("Home Win", 33.33),
        probs.get("Draw", 33.34),
        probs.get("Away Win", 33.33),
    ])

    result = random.choices(["A", "Draw", "B"], weights=weights)[0]

    if result == "A":
        return team_a, team_b, "A"
    if result == "B":
        return team_b, team_a, "B"

    return None, None, "Draw"


def knockout_winner(team_a, team_b, predictor, strengths):
    probs = predict_game(team_a, team_b, predictor, strengths)

    weights = safe_weights([
        probs.get("Home Win", 33.33),
        probs.get("Draw", 33.34),
        probs.get("Away Win", 33.33),
    ])

    result = random.choices(["A", "Draw", "B"], weights=weights)[0]

    if result == "A":
        return team_a
    if result == "B":
        return team_b

    strength_a = get_strength(team_a, strengths)
    strength_b = get_strength(team_b, strengths)
    total = strength_a + strength_b

    if total <= 0 or not np.isfinite(total):
        return random.choice([team_a, team_b])

    chance_a = strength_a / total

    return random.choices(
        [team_a, team_b],
        weights=safe_weights([chance_a, 1 - chance_a])
    )[0]


def simulate_group(group_teams, predictor, strengths):
    table = {}

    for team in group_teams:
        table[team] = {
            "team": team,
            "points": 0,
            "wins": 0,
            "draws": 0,
            "losses": 0,
            "strength": get_strength(team, strengths),
        }

    for i in range(len(group_teams)):
        for j in range(i + 1, len(group_teams)):
            team_a = group_teams[i]
            team_b = group_teams[j]

            winner, loser, result = group_match_result(
                team_a, team_b, predictor, strengths
            )

            if result == "Draw":
                table[team_a]["points"] += 1
                table[team_b]["points"] += 1
                table[team_a]["draws"] += 1
                table[team_b]["draws"] += 1
            else:
                table[winner]["points"] += 3
                table[winner]["wins"] += 1
                table[loser]["losses"] += 1

    return sorted(
        table.values(),
        key=lambda x: (x["points"], x["wins"], x["strength"]),
        reverse=True,
    )

def create_knockout_bracket(qualified, strengths):
    """
    Create a more realistic knockout bracket.
    We do NOT sort teams by strength, because that makes the strongest teams
    get an easier path every time.
    """

    # أول 24 فريق = أول وثاني كل مجموعة
    group_qualified = qualified[:24]

    # آخر 8 = أفضل ثوالث
    best_thirds = qualified[24:]

    group_winners = group_qualified[0::2]
    group_runners_up = group_qualified[1::2]

    opponents_pool = group_runners_up + best_thirds
    random.shuffle(opponents_pool)

    bracket = []

    # نحط أوائل المجموعات ضد فرق من pool
    for winner in group_winners:
        if opponents_pool:
            opponent = opponents_pool.pop()
            bracket.append(winner)
            bracket.append(opponent)

    # باقي الفرق نكملهم عشوائي
    random.shuffle(opponents_pool)

    while len(opponents_pool) >= 2:
        bracket.append(opponents_pool.pop())
        bracket.append(opponents_pool.pop())

    return bracket


def simulate_once(teams, predictor, strengths):
    # Each tournament gets slightly different team form
    tournament_strengths = apply_tournament_form(strengths, noise=0.12)

    groups = create_groups(teams)

    qualified = []
    third_places = []

    for _, group_teams in groups.items():
        ranked = simulate_group(group_teams, predictor, tournament_strengths)

        qualified.append(ranked[0]["team"])
        qualified.append(ranked[1]["team"])
        third_places.append(ranked[2])

    best_third = sorted(
        third_places,
        key=lambda x: (x["points"], x["wins"], x["strength"]),
        reverse=True,
    )[:8]

    qualified.extend([team["team"] for team in best_third])

    current_round = create_knockout_bracket(qualified, tournament_strengths)

    while len(current_round) > 1:
        next_round = []

        for i in range(0, len(current_round), 2):
            winner = knockout_winner(
                current_round[i],
                current_round[i + 1],
                predictor,
                tournament_strengths,
            )
            next_round.append(winner)

        current_round = next_round

    return current_round[0]


def run_simulation(n=1000, predictor=None):
    teams = load_worldcup_teams()

    if len(teams) != 48:
        raise ValueError("worldcup_teams.csv must contain exactly 48 teams.")

    if predictor is None:
        predictor = MatchPredictor()

    elo_strengths = load_elo_strengths()
    fifa_strengths = load_fifa_strengths()

    strengths = {}

    for team in teams:
        elo = get_strength(team, elo_strengths)
        fifa = get_strength(team, fifa_strengths)
        strengths[team] = 0.50 * elo + 0.50 * fifa

    model_prediction_cache.clear()

    winners = []

    for _ in range(n):
        winners.append(simulate_once(teams, predictor, strengths))

    counts = Counter(winners)

    results = pd.DataFrame([
        {
            "team": team,
            "wins": counts.get(team, 0),
            "probability": round((counts.get(team, 0) / n) * 100, 2),
            "strength": round(get_strength(team, strengths), 3),
        }
        for team in teams
    ])

    results = results.sort_values("probability", ascending=False).reset_index(drop=True)

    os.makedirs("outputs", exist_ok=True)
    results.to_csv(OUTPUT_PATH, index=False)

    return results


if __name__ == "__main__":
    df = run_simulation(1000)
    print(df.head(20))