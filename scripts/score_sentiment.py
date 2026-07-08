import pandas as pd
import os
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

def score_dataset(input_path, output_path):
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Cleaned dataset not found at {input_path}")
        
    df = pd.read_csv(input_path)
    
    # Initialize VADER Sentiment Intensity Analyzer
    analyzer = SentimentIntensityAnalyzer()
    
    scores = []
    labels = []
    
    for text in df["cleaned_text"]:
        # Handle cases where cleaned_text might be empty or NaN
        if not isinstance(text, str) or text.strip() == "":
            score = 0.0
            label = "Neutral"
        else:
            sentiment_dict = analyzer.polarity_scores(text)
            score = sentiment_dict["compound"]
            
            # Determine label based on standard VADER thresholds
            if score >= 0.05:
                label = "Positive"
            elif score <= -0.05:
                label = "Negative"
            else:
                label = "Neutral"
                
        scores.append(score)
        labels.append(label)
        
    df["sentiment_score"] = scores
    df["sentiment_label"] = labels
    
    # Ensure output folder exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    df.to_csv(output_path, index=False)
    print(f"Successfully scored dataset. Output written to {output_path}")
    print(f"Sample score:\nCleaned: {df['cleaned_text'].iloc[0]}\nScore: {df['sentiment_score'].iloc[0]} ({df['sentiment_label'].iloc[0]})")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, "data", "cleaned_posts.csv")
    output_path = os.path.join(base_dir, "data", "scored_posts.csv")
    score_dataset(input_path, output_path)
