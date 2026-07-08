import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

def generate_synthetic_data(output_path, num_rows=2000):
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    topics = ["technology", "sports", "politics", "entertainment", "business"]
    
    # Templates for generating realistic texts
    content_templates = {
        "technology": {
            "Positive": [
                "Love the new AI features in Python! 🚀 #AI",
                "New dev tools are a game changer! Super smooth. @github",
                "Quantum computing progress is amazing. #tech #future",
                "Built my first Streamlit app! Very easy. 💻",
                "Amazing new open-source model release! @huggingface #AI"
            ],
            "Negative": [
                "Software update keeps crashing my server! 😡 #bug",
                "API documentation is outdated and useless.",
                "Data breach exposes accounts. Secure your tech! @cyber",
                "Server latency is unacceptable today. 📉 #devops",
                "New hardware is overpriced and underperforms. #fail"
            ],
            "Neutral": [
                "Comparing Python list vs generator memory usage.",
                "Exploring differences between SQL and NoSQL. #database",
                "Tech conference schedule is finalized. @techconf",
                "New framework with async support released.",
                "Transitioning from monolith to microservices."
            ]
        },
        "sports": {
            "Positive": [
                "Unbelievable victory! The team showed great spirit today. 🏆",
                "Spectacular goal in the final minutes was pure genius! @striker",
                "Phenomenal athletic performance today. 💪 #sports",
                "Excited for the upcoming championship match!",
                "Brilliant win for the home team! Great atmosphere. 🎉"
            ],
            "Negative": [
                "Heartbreaking loss today. The defense was painful to watch. 😢",
                "Refereeing in this match was absolutely terrible. @league",
                "Key player got injured in the first half.",
                "Disappointing performance. The team looked lazy. @coach",
                "We had chances but wasted all of them. Frustrating. #fail"
            ],
            "Neutral": [
                "The team is resuming training sessions tomorrow.",
                "Stat analysis of last night's game. #sportsstats",
                "League announced new safety guidelines for the match.",
                "Transfer rumors: clubs interested in signing midfielder.",
                "Pre-match press conference scheduled for Thursday."
            ]
        },
        "politics": {
            "Positive": [
                "Support the new green energy and sustainability bill! 🌍",
                "Diplomatic agreement reached today. Collaboration is key. @diplomacy",
                "Proud of community leaders improving local infrastructure. #progress",
                "New mayor promises transit and school investments. 🚌",
                "Historic turnout at local elections today. Great!"
            ],
            "Negative": [
                "New policy is a disaster. Inflation is rising. 😡 #economy",
                "Politicians arguing instead of passing critical aid. @parliament",
                "Corruption scandals continue to plague administration. #politics",
                "Budget cuts to education are unacceptable.",
                "Protests spark across the city due to tax reforms."
            ],
            "Neutral": [
                "Senate debates proposed budget amendment tomorrow.",
                "Summary of primary voting dates and polling locations. #election",
                "Government spokesperson issued official statement. @gov_press",
                "Analyzing economic impact of the new regulations.",
                "Local officials hold town hall meeting on zoning."
            ]
        },
        "entertainment": {
            "Positive": [
                "New movie is an absolute masterpiece! 🎬 Must watch.",
                "Live concert last night was spectacular! 🎸 @rockband #music",
                "Engaging and well-written season finale! #tvshow",
                "New album is on repeat! Every track is a bop. 🎧 @singer",
                "Heartwarming documentary. Highly recommended! #cinema"
            ],
            "Negative": [
                "Sequel was incredibly boring. Waste of time and money. 🙄",
                "Performance was ruined by poor sound quality.",
                "Plot was predictable and full of holes. @moviereview #fail",
                "Show cancelled after one season. Disappointing news. 💔",
                "Actors did their best, but script was terrible. #flop"
            ],
            "Neutral": [
                "Film festival announced selected entries.",
                "Interview with lead actress discussing her new role. @ent_weekly",
                "New streaming platform launches next month. #streaming",
                "Behind-the-scenes look at production.",
                "Soundtrack will be released on vinyl this year."
            ]
        },
        "business": {
            "Positive": [
                "Incredible quarterly results! Revenue up 25%. 📈 #business",
                "Startups seeing surge in venture capital funding. @fintech",
                "Proud to partner with global distributor. 🤝",
                "Stock market hits record high on strong spending.",
                "Fantastic article on how to scale your business."
            ],
            "Negative": [
                "Layoffs announced at major company. Worrisome signs. 📉 @biznews",
                "Inflation numbers are concerning. Costs are rising. #economy",
                "Supply chain experiencing severe delays. 😡",
                "Retail chain files for bankruptcy after declining sales. #retail",
                "Stock prices plummeted today after CEO resignation. @markets"
            ],
            "Neutral": [
                "Annual shareholder meeting broadcast next Wednesday.",
                "Implications of latest interest rate decision. #finance",
                "Report on second quarter consumer spending trends.",
                "Corporation opening new logistics center in midwest.",
                "Analyzing merger proposal between retail giants. @biz_analyst"
            ]
        }
    }
    
    # Authors pool
    authors = [
        "tech_insider", "coding_ninja", "gadget_guy", "code_craftsman", "data_vizier",
        "sports_fanatic", "goal_getter", "hoops_talk", "soccer_guru", "track_star",
        "news_feed", "pol_observer", "civic_mind", "policy_watch", "vote_daily",
        "movie_buff", "cine_phile", "popcorn_critic", "music_mania", "star_gazer",
        "biz_focus", "market_watcher", "finance_flow", "venture_cap", "startup_launch",
        "alex_jones", "sam_smith", "chris_evans", "taylor_fan", "jordan_stats"
    ]
    
    # Noise components to inject randomly to test cleaning script
    urls = [
        "https://t.co/xyz123abc", "http://bit.ly/shorturl", "https://news.org/article/101",
        "http://example.com/details", "https://blog.tech.co/post-id-99"
    ]
    
    mentions = [
        "@user123", "@my_friend", "@official_account", "@company_corp", "@support_team",
        "@news_center", "@industry_leader", "@influencer_hub", "@random_person"
    ]
    
    emojis = ["😊", "🔥", "🙌", "😂", "🤔", "👀", "💔", "😢", "🎉", "👍", "👎", "🙄", "💀", "📈", "📉"]
    
    data = []
    
    # Start date 30 days ago
    start_date = datetime.now() - timedelta(days=30)
    
    random.seed(42) # For reproducibility
    np.random.seed(42)
    
    for i in range(num_rows):
        post_id = f"POST_{i+1:04d}"
        topic = random.choice(topics)
        sentiment = random.choices(["Positive", "Negative", "Neutral"], weights=[0.45, 0.30, 0.25])[0]
        
        # Pick template
        base_text = random.choice(content_templates[topic][sentiment])
        
        # Inject noise randomly (URL, mention, extra space, emojis)
        text_parts = [base_text]
        
        if random.random() < 0.4:
            text_parts.append(random.choice(urls))
        if random.random() < 0.5:
            text_parts.insert(random.randint(0, len(text_parts)), random.choice(mentions))
        if random.random() < 0.3:
            text_parts.append(random.choice(emojis))
            
        text = "  ".join(text_parts) # Join with extra spaces
        
        # Add random leading/trailing space sometimes
        if random.random() < 0.2:
            text = "   " + text + "  "
            
        author = random.choice(authors) + str(random.randint(10, 99))
        
        # Random date in last 30 days
        random_seconds = random.randint(0, 30 * 24 * 60 * 60)
        post_datetime = start_date + timedelta(seconds=random_seconds)
        date_str = post_datetime.strftime("%Y-%m-%d %H:%M:%S")
        
        # Log-normal likes
        likes = int(np.random.lognormal(mean=4.0, sigma=1.2))
        likes = min(max(likes, 0), 50000) # clip
        
        # Retweets proportional to likes
        retweets = int(likes * random.uniform(0.05, 0.35))
        retweets = min(max(retweets, 0), 15000)
        
        data.append({
            "post_id": post_id,
            "text": text,
            "author": author,
            "date": date_str,
            "likes": likes,
            "retweets": retweets,
            "topic": topic
        })
        
    df = pd.DataFrame(data)
    df.to_csv(output_path, index=False)
    print(f"Successfully generated {len(df)} synthetic rows at {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_path = os.path.join(base_dir, "data", "raw_posts.csv")
    generate_synthetic_data(output_path, 2000)
