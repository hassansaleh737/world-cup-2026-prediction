# AI World Cup 2026 Prediction System

An AI-powered system that predicts football match results and simulates the FIFA World Cup 2026 winner using historical international match data, team form, goals statistics, FIFA rankings, and Elo ratings.

## Project Overview

This project uses machine learning to predict match outcomes between national teams and run World Cup tournament simulations to estimate the most likely winner.

The system includes:

* Match result prediction
* World Cup 2026 simulation
* Team strength analysis
* FIFA ranking and Elo rating features
* Streamlit web application interface

## Features

* Predict match results between two national teams
* Simulate the World Cup tournament multiple times
* Generate winning probabilities for teams
* Display results in an interactive Streamlit app
* Use historical football data for feature engineering

## Project Structure

```text
world-cup-2026-prediction/
│
├── assets/
│   ├── match_prediction/
│   └── simulation_results.png
│
├── src/
│   ├── app.py
│   ├── data_preprocessing.py
│   ├── feature_engineering.py
│   ├── fetch_elo.py
│   ├── predict_match.py
│   ├── team_strength.py
│   ├── tournament_simulation.py
│   └── train_model.py
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Data

The dataset files are not included in this repository.

Please place the required CSV files inside:

```text
data/external/
```

Required files may include:

```text
worldcup_teams.csv
fifa_rankings.csv
elo_ratings.csv
current_elo.csv
team_strength.csv
```

## Installation

Clone the repository:

```bash
git clone https://github.com/USERNAME/world-cup-2026-prediction.git
cd world-cup-2026-prediction
```

Create and activate a virtual environment:

```bash
python -m venv worldcup_env
worldcup_env\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the App

```bash
streamlit run src/app.py
```

or:

```bash
streamlit run main.py
```

## Screenshots

### Match Prediction

![Match Prediction](assets/match_prediction/match_prediction_result.png)

### World Cup Simulation Results

![Simulation Results](assets/simulation_results/simulation_results.png)

## Technologies Used

* Python
* Pandas
* NumPy
* Scikit-learn
* Streamlit
* Matplotlib
* Machine Learning
* Monte Carlo Simulation

## Notes

This project is for educational and experimental purposes. Football predictions are uncertain and depend on many real-world factors such as injuries, squad changes, tactics, and tournament conditions.


