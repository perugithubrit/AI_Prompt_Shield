import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import joblib

def train_model():
    # 1. Load data
    df = pd.read_csv("data/prompts_dataset.csv")
    
    # 2. Convert text to numbers (Vectorization)
    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(df['text'])
    y = df['label']
    
    # 3. Train a simple model
    model = LogisticRegression()
    model.fit(X, y)
    
    # 4. Save the model and vectorizer for later use in the API
    joblib.dump(model, "models/detector_model.pkl")
    joblib.dump(vectorizer, "models/vectorizer.pkl")
    print("Model trained and saved in models/ folder.")

if __name__ == "__main__":
    train_model()