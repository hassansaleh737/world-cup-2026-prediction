import sys
import os

sys.path.append(os.path.abspath("."))

import streamlit as st
import pandas as pd

from src.predict_match import MatchPredictor
from src.tournament_simulation import run_simulation


st.set_page_config(
    page_title="AI World Cup 2026",
    page_icon="⚽",
    layout="wide"
)


@st.cache_resource
def load_predictor():
    return MatchPredictor()


@st.cache_data
def load_teams():
    return sorted(
        pd.read_csv("data/external/worldcup_teams.csv")["team"]
        .dropna()
        .tolist()
    )


teams = load_teams()

st.title("⚽ AI World Cup 2026 Prediction System")
st.markdown("### Predict Match Results & World Cup Winner")

tab1, tab2 = st.tabs(["🏆 Match Prediction", "🌍 World Cup Simulation"])


with tab1:
    col1, col2 = st.columns(2)

    with col1:
        team_a = st.selectbox(
            "Home Team",
            teams,
            index=teams.index("Argentina") if "Argentina" in teams else 0
        )

    with col2:
        team_b = st.selectbox(
            "Away Team",
            teams,
            index=teams.index("France") if "France" in teams else 1
        )
    if st.button("Predict Match"):
    
      if team_a == team_b:
        st.error("Please select two different teams.")
      else:
        with st.spinner("Loading model and predicting..."):
            predictor = load_predictor()
            result = predictor.predict_neutral_match(team_a, team_b)

        c1, c2, c3 = st.columns(3)

        c1.metric(f"{team_a} Win", f"{result['Team A Win']}%")
        c2.metric("Draw", f"{result['Draw']}%")
        c3.metric(f"{team_b} Win", f"{result['Team B Win']}%")
        chart_df = pd.DataFrame({
            "Result": [
            f"{team_a} Win",
           "Draw",
           f"{team_b} Win"
        ],
          "Probability": [
        result["Team A Win"],
        result["Draw"],
        result["Team B Win"]
        ]
       })

        st.bar_chart(
            chart_df,
            x="Result",
            y="Probability",
            use_container_width=True
        )


with tab2:
    simulations = st.slider(
        "Number of Simulations",
        min_value=100,
        max_value=6000,
        value=1000,
        step=100
    )

    if st.button("Run World Cup Simulation"):
        with st.spinner(f"Running {simulations} simulations..."):
            predictor = load_predictor()
            df = run_simulation(
                simulations,
                predictor=predictor
            )

        st.subheader("🏆 World Cup Winner Probabilities")

        st.dataframe(
            df,
            use_container_width=True
        )

        top_df = df.head(15)

        st.bar_chart(
            top_df,
            x="team",
            y="probability",
            use_container_width=True
        )