from src.data_preprocessing import preprocess_results
from src.feature_engineering import create_features
from src.train_model import train

if __name__ == "__main__":
    preprocess_results()
    create_features()
    train()