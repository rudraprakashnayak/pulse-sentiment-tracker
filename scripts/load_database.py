import pandas as pd
import sqlite3
import os

def load_data_to_sqlite(csv_path, db_path):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Scored dataset not found at {csv_path}")
        
    # Read the scored CSV data
    df = pd.read_csv(csv_path)
    
    # Ensure output database directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    # Establish SQLite database connection
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Load dataframe into SQLite table (replaces the table if it already exists)
    df.to_sql("posts", conn, if_exists="replace", index=False)
    print(f"Successfully loaded {len(df)} rows into table 'posts' in database '{db_path}'")
    
    # Define the 8 analytical SQL queries
    queries = {
        "1. Sentiment Distribution Overall": """
            SELECT sentiment_label, 
                   COUNT(*) as post_count, 
                   ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM posts), 2) as percentage
            FROM posts
            GROUP BY sentiment_label
            ORDER BY post_count DESC;
        """,
        "2. Sentiment Trend by Date (Average Compound Score and Count)": """
            SELECT DATE(date) as post_date, 
                   ROUND(AVG(sentiment_score), 4) as avg_sentiment_score, 
                   COUNT(*) as post_count
            FROM posts
            GROUP BY post_date
            ORDER BY post_date;
        """,
        "3. Most Positive/Negative Topics (Ranked by Average Score)": """
            SELECT topic, 
                   ROUND(AVG(sentiment_score), 4) as avg_sentiment_score
            FROM posts
            GROUP BY topic
            ORDER BY avg_sentiment_score DESC;
        """,
        "4. Average Sentiment Breakdown by Topic": """
            SELECT topic,
                   SUM(CASE WHEN sentiment_label = 'Positive' THEN 1 ELSE 0 END) as positive_posts,
                   SUM(CASE WHEN sentiment_label = 'Neutral' THEN 1 ELSE 0 END) as neutral_posts,
                   SUM(CASE WHEN sentiment_label = 'Negative' THEN 1 ELSE 0 END) as negative_posts,
                   COUNT(*) as total_posts
            FROM posts
            GROUP BY topic
            ORDER BY total_posts DESC;
        """,
        "5. Top 3 Posts by Engagement (Likes + Retweets) per Sentiment Category": """
            WITH RankedPosts AS (
                SELECT sentiment_label, 
                       post_id, 
                       SUBSTR(cleaned_text, 1, 80) || '...' as truncated_text, 
                       topic, 
                       (likes + retweets) as engagement_score,
                       likes,
                       retweets,
                       ROW_NUMBER() OVER (PARTITION BY sentiment_label ORDER BY (likes + retweets) DESC) as rank
                FROM posts
            )
            SELECT sentiment_label, rank, post_id, truncated_text, topic, engagement_score, likes, retweets
            FROM RankedPosts
            WHERE rank <= 3;
        """,
        "6. Daily Post Volume by Sentiment": """
            SELECT DATE(date) as post_date,
                   SUM(CASE WHEN sentiment_label = 'Positive' THEN 1 ELSE 0 END) as positive_volume,
                   SUM(CASE WHEN sentiment_label = 'Neutral' THEN 1 ELSE 0 END) as neutral_volume,
                   SUM(CASE WHEN sentiment_label = 'Negative' THEN 1 ELSE 0 END) as negative_volume,
                   COUNT(*) as total_volume
            FROM posts
            GROUP BY post_date
            ORDER BY post_date;
        """,
        "7. Engagement Rate by Topic (Average Likes + Retweets)": """
            SELECT topic, 
                   ROUND(AVG(likes + retweets), 2) as avg_engagement,
                   ROUND(AVG(likes), 2) as avg_likes,
                   ROUND(AVG(retweets), 2) as avg_retweets
            FROM posts
            GROUP BY topic
            ORDER BY avg_engagement DESC;
        """,
        "8. Topic Volume Distribution": """
            SELECT topic, 
                   COUNT(*) as post_count,
                   ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM posts), 2) as percentage
            FROM posts
            GROUP BY topic
            ORDER BY post_count DESC;
        """
    }
    
    # Execute and print results for each query
    print("\n" + "="*50)
    print("RUNNING DATABASE ANALYTICAL SQL QUERIES")
    print("="*50)
    
    for title, query in queries.items():
        print(f"\n--- {title} ---")
        query_df = pd.read_sql_query(query, conn)
        print(query_df.to_string(index=False))
        
    conn.close()
    print("\nDatabase operations completed successfully.")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, "data", "scored_posts.csv")
    db_path = os.path.join(base_dir, "data", "sentiment.db")
    load_data_to_sqlite(input_path, db_path)
