import pandas as pd
import re
import os

def clean_text_fn(text):
    if not isinstance(text, str):
        return ""
    
    # 1. Remove URLs (http/https and www)
    text = re.sub(r"https?://\S+|www\.\S+", "", text)
    
    # 2. Remove mentions (@username)
    text = re.sub(r"@\w+", "", text)
    
    # 3. Keep the hashtag words but remove the '#' symbol
    text = re.sub(r"#(\w+)", r"\1", text)
    
    # 4. Remove emojis (strip non-ASCII characters)
    # This is a robust way to strip emojis for English text
    text = text.encode('ascii', 'ignore').decode('ascii')
    
    # 5. Remove special characters but keep alphanumeric, spaces, and basic punctuation
    # VADER utilizes punctuation like ! and ? for sentiment intensity, so we preserve them
    text = re.sub(r"[^\w\s.,!?'\"-]", "", text)
    
    # 6. Remove extra whitespace
    text = re.sub(r"\s+", " ", text)
    text = text.strip()
    
    return text

def clean_dataset(input_path, output_path):
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input raw dataset not found at {input_path}")
        
    df = pd.read_csv(input_path)
    
    # Create the cleaned_text column
    df["cleaned_text"] = df["text"].apply(clean_text_fn)
    
    # Ensure output folder exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    df.to_csv(output_path, index=False)
    print(f"Successfully cleaned dataset. Output written to {output_path}")
    print(f"Sample clean:\nRaw: {df['text'].iloc[0]}\nCleaned: {df['cleaned_text'].iloc[0]}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, "data", "raw_posts.csv")
    output_path = os.path.join(base_dir, "data", "cleaned_posts.csv")
    clean_dataset(input_path, output_path)
