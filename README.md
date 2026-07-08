# Pulse: Twitter & Social Sentiment Tracker

Pulse is an end-to-end Python data pipeline and interactive analytics dashboard that ingests, cleans, analyzes, and visualizes the sentiment of social media posts.

## 📌 Project Overview
Pulse helps track public perception of topics across technology, sports, politics, entertainment, and business. 

> [!IMPORTANT]
> **No Machine Learning models are trained in this project.** 
> Sentiment scoring is entirely **rule-based/lexicon-based** using the **VADER (Valence Aware Dictionary and sEntiment Reasoner)** NLP library. VADER computes a compound sentiment score based on grammatical rules and a pre-defined lexicon of words mapped to intensity levels. This ensures the app remains lightweight, extremely fast, completely deterministic, and deployable on standard hosting environments without GPU/heavy dependency requirements.

---

## 🚀 Key Features
- **Data Generator**: Generates thousands of realistic social media posts containing emojis, hashtags, URLs, mentions, and varied engagement (likes/retweets).
- **Text Processing Pipeline**: Cleans raw posts by removing URLs, mentions, emojis, and extra spacing using custom regular expressions while preserving semantic punctuation and hashtag keywords.
- **VADER Sentiment Engine**: Automatically assigns continuous polarity scores (-1.0 to +1.0) and categorical labels (`Positive`/`Negative`/`Neutral`).
- **SQLite Storage**: Efficiently stores and organizes scored data into a SQLite database (`data/sentiment.db`) and executes analytical queries for trend extraction.
- **Interactive Dashboard**: Features:
  - KPI Metrics (Total analyzed, sentiment percentages).
  - Multi-select filters for Topic, Sentiment Category, and Date range.
  - Interactive Plotly visualizations (Sentiment Distribution Pie Chart, Sentiment Score Trend Line, Topic Averages Bar, Word Frequencies by Category).
  - Searchable data explorer.

---

## 🛠️ Tech Stack
- **Language**: Python
- **Core Processing**: Pandas, Regular Expressions (`re`)
- **Sentiment Engine**: VADER (`vaderSentiment`)
- **Database**: SQLite3
- **Web App UI**: Streamlit
- **Visualizations**: Plotly Express, Plotly Graph Objects

---

## 📂 Project Structure
```
sentiment_tracker/
├── data/
│   ├── raw_posts.csv           # Raw generated posts dataset
│   ├── cleaned_posts.csv       # Dataset after URL/mention/emoji cleaning
│   ├── scored_posts.csv        # Dataset with VADER sentiment scores
│   └── sentiment.db            # SQLite database containing final table
├── scripts/
│   ├── generate_data.py        # Generates realistic synthetic posts
│   ├── clean_text.py           # Cleans text using re and pandas
│   ├── score_sentiment.py      # Computes VADER sentiment metrics
│   └── load_database.py        # Loads data into SQLite and runs diagnostic SQL queries
├── app.py                      # Streamlit interactive dashboard
├── requirements.txt            # Python dependencies (exact pinned versions)
└── README.md                   # Project documentation (this file)
```

---

## 💻 Local Setup & Installation

### 1. Clone the Repository
Clone this repository to your local machine:
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Set Up a Virtual Environment (Optional but Recommended)
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install Pinned Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Data Pipeline
Run the following scripts sequentially from the repository root directory to generate, process, and load the dataset:
```bash
# Generate synthetic dataset (2,000 rows)
python scripts/generate_data.py

# Clean text (removes URLs, mentions, emojis)
python scripts/clean_text.py

# Calculate VADER sentiment scores
python scripts/score_sentiment.py

# Load data into SQLite and run analytical reports
python scripts/load_database.py
```

### 5. Launch the Streamlit App
```bash
streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser to view the live dashboard!

---

## 🌐 Live Deployment

### Live Demo Link
🔗 [Streamlit Community Cloud Link (Placeholder)]

### App Screenshots
*Placeholder for dashboard screenshots:*
*(Add your screenshots here after deployment)*
