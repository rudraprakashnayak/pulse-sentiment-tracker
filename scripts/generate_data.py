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
                "Absolutely love the new AI features in Python! 🚀 It makes coding so much faster.",
                "The new developer tools are a game changer. Super smooth integration and performance! @github",
                "Fascinating progress in quantum computing today. The future is arriving faster than we think! #tech #future",
                "Just built my first Streamlit app and it was incredibly easy! Highly recommend for data scientists. 💻",
                "Kudos to the team for the new open-source model release. The benchmarks are amazing! @huggingface #AI"
            ],
            "Negative": [
                "So frustrated with the new software update. It keeps crashing my server! 😡 #bug #techfail",
                "The API documentation is completely outdated and useless. Spent hours debugging a simple issue.",
                "Another data breach exposes millions of accounts. When will these tech companies take security seriously? @cybersecurity",
                "The server latency is unacceptable today. Services are crawling. 📉 #devops",
                "This new hardware is overpriced and underperforms. Don't waste your money. @reviewchannel"
            ],
            "Neutral": [
                "Comparing the memory usage of Python list vs generator for large datasets. Details: http://techblog.com/python-memory",
                "Exploring the difference between SQL and NoSQL databases for web applications. #database",
                "The tech conference schedule for next month has been finalized. @techconf",
                "New framework released today with support for asynchronous operations. http://framework.org",
                "A discussion on the transition from monolith to microservices architecture."
            ]
        },
        "sports": {
            "Positive": [
                "What an unbelievable victory! 🏆 The team showed incredible character and spirit today.",
                "That spectacular goal in the final minutes was pure genius! Worth watching on repeat. @striker #champions",
                "Phenomenal athletic performance today. The hard work and training really paid off! 💪 #sports",
                "So excited for the upcoming championship match! Both teams are in top form.",
                "A brilliant win for the home team! The stadium atmosphere was absolutely electric. 🎉"
            ],
            "Negative": [
                "A heartbreaking loss today. The defensive mistakes were painful to watch. 😢",
                "The refereeing in this match was absolutely terrible. Unfair decisions cost us the game. @league #refereefail",
                "Key player got injured in the first half. This is a massive blow to our championship hopes.",
                "Extremely disappointing performance. The team looked lazy and completely lack luster today. @coach",
                "We had so many chances to score but wasted all of them. Frustrating game. #disappointed"
            ],
            "Neutral": [
                "The team is resuming training sessions tomorrow ahead of the weekend match. http://sportsnews.com",
                "Stat analysis: comparing the possession stats of both teams from last night's game. #sportsstats",
                "The league announced new safety guidelines for the upcoming tournament.",
                "Transfer rumors: several clubs are reportedly interested in signing the young midfielder. @transfers",
                "Pre-match press conference scheduled for Thursday morning."
            ]
        },
        "politics": {
            "Positive": [
                "Highly encourage the new legislative bill focusing on green energy and sustainability. A great step forward! 🌍",
                "Excellent diplomatic agreement reached today. Collaboration is key to solving global issues. @diplomacy",
                "Proud to see the community leaders working together to improve public infrastructure. #progress #community",
                "The newly elected mayor promises major investments in public transit and schools. 🚌",
                "Historic turnout at the local elections today. Great to see democracy in action!"
            ],
            "Negative": [
                "The new policy proposals are a complete disaster. It's going to increase inflation even more. 😡 #economy #fail",
                "Politicians are arguing again instead of passing critical aid bills. Extremely frustrating. @parliament",
                "Corruption scandals continue to plague the administration. We need transparency and accountability! #politics",
                "The public budget cuts to education are unacceptable. We are failing our future generations.",
                "Protests spark across the city due to the controversial tax reforms. http://newsfeed.com/protests"
            ],
            "Neutral": [
                "The senate is scheduled to debate the proposed budget amendment tomorrow morning.",
                "A summary of the primary voting dates and polling locations. #election2026",
                "The government spokesperson issued a official statement regarding the trade negotiations. @gov_press",
                "Analyzing the potential economic impact of the new regulations. http://analysis.org",
                "Local officials hold a public town hall meeting to address zoning laws."
            ]
        },
        "entertainment": {
            "Positive": [
                "Just watched the new movie and it was an absolute masterpiece! 🎬 Outstanding acting and visuals.",
                "The live concert last night was spectacular! The band played all their classic hits. 🎸 @rockband #music",
                "Such an engaging and well-written season finale. Can't wait for the next season! #tvshow",
                "This new album is on repeat! Every single track is a bop. 🎧 @singer",
                "A heartwarming documentary that everyone should watch. Highly recommended! #cinema"
            ],
            "Negative": [
                "The highly anticipated sequel was incredibly boring. A total waste of time and money. 🙄",
                "The performance was ruined by poor sound quality and organization. Very disappointing night.",
                "The movie plot was predictable and full of plot holes. Don't believe the hype. @moviereview #fail",
                "The show has been cancelled after just one season. Truly disappointing news for the fans. 💔",
                "The actors did their best, but the script was terrible. #flop"
            ],
            "Neutral": [
                "The film festival announced its official lineup of selected entries. http://filmfestival.com",
                "Interview with the lead actress discussing her role in the upcoming drama. @entertainment_weekly",
                "A new streaming platform is set to launch next month with classic movies. #streaming",
                "Behind-the-scenes look at the production of the historical drama.",
                "The soundtrack for the game will be released on vinyl later this year."
            ]
        },
        "business": {
            "Positive": [
                "Incredible quarterly results! Revenue increased by 25% year-over-year. Great work team! 📈 #business",
                "Startups in the tech sector are seeing a surge in venture capital funding this month. @fintech",
                "Very proud to announce our partnership with a leading global distributor. Exciting times ahead! 🤝",
                "The stock market hits a record high as economic indicators show strong consumer spending.",
                "A fantastic article on how to scale your business sustainably. http://bizgrowth.com/scaling #entrepreneur"
            ],
            "Negative": [
                "Layoffs announced at another major company. Worrisome signs for the job market. 📉 @biznews",
                "The recent inflation numbers are concerning. Businesses are struggling with rising supply costs. #economy",
                "Our supply chain is experiencing severe delays. Shipping costs have doubled. 😡",
                "The retail chain files for bankruptcy after years of declining sales. #retailcrisis",
                "Stock prices plummeted today following the CEO's unexpected resignation. @markets"
            ],
            "Neutral": [
                "The annual shareholder meeting will be broadcast online next Wednesday. http://companyir.com",
                "Understanding the implications of the federal reserve's latest interest rate decision. #finance",
                "A report on the consumer spending trends in the second quarter of the fiscal year.",
                "The corporation is opening a new logistics center in the midwest region.",
                "Analyzing the merger proposal between the two retail giants. @biz_analyst"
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
