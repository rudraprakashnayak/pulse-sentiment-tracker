import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import os
import re
from collections import Counter

# Set page configuration
st.set_page_config(
    page_title="Pulse - Social Sentiment Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS for styling
st.markdown("""
<style>
    /* Main Background & Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Title styling */
    .dashboard-title {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #4f46e5 0%, #06b6d4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .dashboard-subtitle {
        font-size: 1rem;
        color: #6b7280;
        margin-bottom: 2rem;
    }
    
    /* Metric Card Styling */
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        border: 1px solid #e5e7eb;
        text-align: center;
        transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    }
    .metric-title {
        font-size: 0.875rem;
        font-weight: 600;
        color: #4b5563;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
    }
    .metric-value {
        font-size: 2.25rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }
    
    /* Sentiment Colors */
    .color-total { color: #4f46e5; }
    .color-pos { color: #10b981; }
    .color-neu { color: #6b7280; }
    .color-neg { color: #ef4444; }
    
    /* Footer */
    .footer {
        text-align: center;
        margin-top: 3rem;
        font-size: 0.85rem;
        color: #9ca3af;
    }
</style>
""", unsafe_allow_html=True)

# Database path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "sentiment.db")

def init_database_if_missing():
    # Check if database file exists
    if not os.path.exists(DB_PATH):
        raw_posts_path = os.path.join(BASE_DIR, "data", "raw_posts.csv")
        cleaned_posts_path = os.path.join(BASE_DIR, "data", "cleaned_posts.csv")
        scored_posts_path = os.path.join(BASE_DIR, "data", "scored_posts.csv")
        
        # Fallback if raw posts is missing (generate it)
        if not os.path.exists(raw_posts_path):
            from scripts.generate_data import generate_synthetic_data
            generate_synthetic_data(raw_posts_path, 2000)
            
        # Import and run cleaning, scoring, loading
        from scripts.clean_text import clean_dataset
        from scripts.score_sentiment import score_dataset
        from scripts.load_database import load_data_to_sqlite
        
        clean_dataset(raw_posts_path, cleaned_posts_path)
        score_dataset(cleaned_posts_path, scored_posts_path)
        load_data_to_sqlite(scored_posts_path, DB_PATH)

# Initialize database on startup if missing
init_database_if_missing()

@st.cache_data
def load_all_data():
    if not os.path.exists(DB_PATH):
        return pd.DataFrame()
        
    conn = sqlite3.connect(DB_PATH)
    # Read dates as datetime objects directly
    df = pd.read_sql_query("SELECT * FROM posts", conn)
    df["date"] = pd.to_datetime(df["date"])
    conn.close()
    return df

# Load initial dataset
df_all = load_all_data()

# Stop app execution if data couldn't be loaded
if df_all.empty:
    st.info("No data available. Please check the logs.")
    st.stop()

# --- SIDEBAR FILTERS ---
st.sidebar.image("https://img.icons8.com/color/96/twitter--v1.png", width=60)
st.sidebar.markdown("## Pulse Analytics Filters")
st.sidebar.write("Refine your dashboard views using the options below:")

# Date Range Filter
min_date = df_all["date"].min().date()
max_date = df_all["date"].max().date()

start_date, end_date = st.sidebar.date_input(
    "Date Range",
    value=[min_date, max_date],
    min_value=min_date,
    max_value=max_date
)

# Convert to datetime for filtering
start_datetime = pd.to_datetime(start_date)
end_datetime = pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)

# Topic Filter
available_topics = sorted(df_all["topic"].unique())
selected_topics = st.sidebar.multiselect(
    "Topics",
    options=available_topics,
    default=available_topics
)

# Sentiment Filter
available_sentiments = ["Positive", "Neutral", "Negative"]
selected_sentiments = st.sidebar.multiselect(
    "Sentiment Labels",
    options=available_sentiments,
    default=available_sentiments
)

# Filter dataframe based on selections
df_filtered = df_all[
    (df_all["date"] >= start_datetime) & 
    (df_all["date"] <= end_datetime) &
    (df_all["topic"].isin(selected_topics)) &
    (df_all["sentiment_label"].isin(selected_sentiments))
]

# --- MAIN DASHBOARD HEADER ---
st.markdown('<div class="dashboard-title">Pulse: Twitter & Social Sentiment Tracker</div>', unsafe_allow_html=True)
st.markdown('<div class="dashboard-subtitle">An end-to-end sentiment intelligence pipeline powered by VADER rule-based lexicon scoring</div>', unsafe_allow_html=True)

# Handle cases where filter results in empty dataframe
if df_filtered.empty:
    st.warning("No posts matches the selected filters. Please expand your filtering criteria in the sidebar.")
    st.stop()

# --- KPI CARDS SECTION ---
total_posts = len(df_filtered)
pos_count = len(df_filtered[df_filtered["sentiment_label"] == "Positive"])
neu_count = len(df_filtered[df_filtered["sentiment_label"] == "Neutral"])
neg_count = len(df_filtered[df_filtered["sentiment_label"] == "Negative"])

pct_pos = (pos_count / total_posts * 100) if total_posts > 0 else 0
pct_neu = (neu_count / total_posts * 100) if total_posts > 0 else 0
pct_neg = (neg_count / total_posts * 100) if total_posts > 0 else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Total Analyzed</div>
        <div class="metric-value color-total">{total_posts:,}</div>
        <div style="font-size: 0.85rem; color: #6b7280;">Filtered Social Posts</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Positive Sentiment</div>
        <div class="metric-value color-pos">{pct_pos:.1f}%</div>
        <div style="font-size: 0.85rem; color: #6b7280;">{pos_count:,} posts</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Neutral Sentiment</div>
        <div class="metric-value color-neu">{pct_neu:.1f}%</div>
        <div style="font-size: 0.85rem; color: #6b7280;">{neu_count:,} posts</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Negative Sentiment</div>
        <div class="metric-value color-neg">{pct_neg:.1f}%</div>
        <div style="font-size: 0.85rem; color: #6b7280;">{neg_count:,} posts</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- CHARTS SECTION (GRID LAYOUT) ---
chart_col1, chart_col2 = st.columns(2)

# Chart 1: Sentiment Distribution (Pie Chart)
with chart_col1:
    st.subheader("Sentiment Distribution Overall")
    
    distribution_df = df_filtered["sentiment_label"].value_counts().reset_index()
    distribution_df.columns = ["Sentiment", "Count"]
    
    # Premium color mapping
    colors_map = {
        "Positive": "#10b981",  # Emerald Green
        "Neutral": "#6b7280",   # Slate Gray
        "Negative": "#ef4444"   # Coral Red
    }
    
    fig_pie = px.pie(
        distribution_df,
        values="Count",
        names="Sentiment",
        color="Sentiment",
        color_discrete_map=colors_map,
        hole=0.45,
        labels={"Sentiment": "Category", "Count": "Number of Posts"}
    )
    
    fig_pie.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hoverinfo="label+value+percent",
        marker=dict(line=dict(color="#ffffff", width=2))
    )
    
    fig_pie.update_layout(
        margin=dict(t=10, b=10, l=10, r=10),
        height=320,
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# Chart 2: Sentiment Trend Over Time (Line Chart)
with chart_col2:
    st.subheader("Sentiment Trend Over Time")
    
    # Group by date to get average sentiment score and count
    trend_df = df_filtered.copy()
    trend_df["date_only"] = trend_df["date"].dt.date
    
    trend_grouped = trend_df.groupby("date_only").agg(
        avg_score=("sentiment_score", "mean"),
        post_count=("post_id", "count")
    ).reset_index()
    
    fig_line = go.Figure()
    
    # Add sentiment score line
    fig_line.add_trace(go.Scatter(
        x=trend_grouped["date_only"],
        y=trend_grouped["avg_score"],
        mode="lines+markers",
        name="Avg Sentiment Score",
        line=dict(color="#4f46e5", width=3, shape="spline"),
        marker=dict(size=6, color="#4f46e5", symbol="circle"),
        hovertemplate="Date: %{x}<br>Avg Score: %{y:.3f}<extra></extra>"
    ))
    
    # Add a zero threshold reference line
    fig_line.add_shape(
        type="line",
        x0=trend_grouped["date_only"].min(),
        y0=0,
        x1=trend_grouped["date_only"].max(),
        y1=0,
        line=dict(color="#d1d5db", width=1, dash="dash")
    )
    
    fig_line.update_layout(
        xaxis=dict(showgrid=True, gridcolor="#f3f4f6", title="Date"),
        yaxis=dict(showgrid=True, gridcolor="#f3f4f6", title="Sentiment Score", range=[-1.05, 1.05]),
        margin=dict(t=20, b=10, l=10, r=10),
        height=320,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        hovermode="x unified"
    )
    st.plotly_chart(fig_line, use_container_width=True)

# Second row of charts
chart_col3, chart_col4 = st.columns(2)

# Chart 3: Average Sentiment by Topic (Bar Chart)
with chart_col3:
    st.subheader("Average Sentiment Score by Topic")
    
    topic_grouped = df_filtered.groupby("topic")["sentiment_score"].mean().reset_index()
    topic_grouped = topic_grouped.sort_values(by="sentiment_score", ascending=True)
    
    # Assign colors dynamically based on score: positive gets green gradient, negative gets red
    topic_grouped["color"] = topic_grouped["sentiment_score"].apply(
        lambda x: "#10b981" if x >= 0.15 else ("#3b82f6" if x >= 0.05 else ("#6b7280" if x >= -0.05 else "#ef4444"))
    )
    
    fig_bar = px.bar(
        topic_grouped,
        x="sentiment_score",
        y="topic",
        orientation="h",
        labels={"sentiment_score": "Average Compound Score", "topic": "Topic"},
        color="topic",
        color_discrete_sequence=topic_grouped["color"].tolist()
    )
    
    fig_bar.update_layout(
        showlegend=False,
        margin=dict(t=20, b=10, l=10, r=10),
        height=320,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridcolor="#f3f4f6", range=[-0.2, 0.6]),
        yaxis=dict(showgrid=False)
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# Chart 4: Word Frequency (Top Words per Sentiment Category)
with chart_col4:
    st.subheader("Top Words by Sentiment Category")
    
    # Selection of category specifically for word count
    word_sentiment_choice = st.selectbox(
        "Select Sentiment Category for Word Frequency:",
        options=["Positive", "Neutral", "Negative"],
        index=0
    )
    
    # Common English stopwords to filter out
    STOPWORDS = set([
        "the", "and", "a", "of", "to", "is", "in", "it", "that", "this", "for", "on", "with", "as", "at", "by", "an", "be", "was", "are", "or", "from", 
        "you", "my", "your", "we", "they", "he", "she", "i", "but", "so", "our", "their", "just", "get", "new", "about", "what", "how", "up", "out", 
        "more", "now", "here", "today", "day", "will", "can", "has", "have", "would", "about", "all", "its", "am", "me", "been", "hasnt", 
        "had", "does", "do", "did", "were", "go", "some", "one", "like", "very", "so", "than", "then", "them", "too", "also", "could", "should",
        "hasn", "haven", "hadn", "wasn", "weren"
    ])
    
    # Filter dataset for word count
    word_subset = df_filtered[df_filtered["sentiment_label"] == word_sentiment_choice]
    
    words_list = []
    for text in word_subset["cleaned_text"].dropna():
        # Lowercase and split
        tokens = text.lower().split()
        for token in tokens:
            # Strip non-alphanumeric characters
            token = re.sub(r"[^\w]", "", token)
            # Filter tokens
            if token and token not in STOPWORDS and len(token) > 2:
                words_list.append(token)
                
    if words_list:
        counter = Counter(words_list)
        word_freq_df = pd.DataFrame(counter.most_common(12), columns=["Word", "Count"])
        word_freq_df = word_freq_df.sort_values(by="Count", ascending=True)
        
        # Color matching selection
        chart_color = colors_map[word_sentiment_choice]
        
        fig_word_bar = px.bar(
            word_freq_df,
            x="Count",
            y="Word",
            orientation="h",
            labels={"Count": "Frequency Count", "Word": "Word"},
        )
        
        fig_word_bar.update_traces(marker_color=chart_color, marker_line=dict(color="#ffffff", width=1))
        
        fig_word_bar.update_layout(
            margin=dict(t=10, b=10, l=10, r=10),
            height=250,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=True, gridcolor="#f3f4f6"),
            yaxis=dict(showgrid=False)
        )
        st.plotly_chart(fig_word_bar, use_container_width=True)
    else:
        st.info("Not enough words found in the filtered selection to generate chart.")

st.markdown("<br><hr>", unsafe_allow_html=True)

# --- SEARCHABLE DATA TABLE ---
st.subheader("Explore Social Posts Database")
st.write("Use the search bar in the table below to filter posts, examine scores, and verify VADER classification.")

# Table search input
search_query = st.text_input("🔍 Search posts text...", placeholder="Type keywords (e.g. 'update', 'win', 'policy')...")

# Filter table by search query
if search_query:
    df_table = df_filtered[df_filtered["text"].str.contains(search_query, case=False, na=False)]
else:
    df_table = df_filtered.copy()

# Select columns to display
columns_to_show = ["post_id", "topic", "author", "date", "text", "likes", "retweets", "sentiment_score", "sentiment_label"]
df_table_display = df_table[columns_to_show].copy()

# Format date column for display
df_table_display["date"] = df_table_display["date"].dt.strftime("%Y-%m-%d %H:%M:%S")

# Format original text to fit nicely in the table without overflow
df_table_display["text"] = df_table_display["text"].apply(
    lambda x: (x[:75] + "...") if isinstance(x, str) and len(x) > 78 else x
)

# Show table
st.dataframe(
    df_table_display,
    column_config={
        "post_id": st.column_config.TextColumn("Post ID", width="medium"),
        "topic": st.column_config.TextColumn("Topic", width="medium"),
        "author": st.column_config.TextColumn("Author", width="medium"),
        "date": st.column_config.TextColumn("Timestamp", width="medium"),
        "text": st.column_config.TextColumn("Original Text", width="large"),
        "likes": st.column_config.NumberColumn("Likes", width="small", format="%d"),
        "retweets": st.column_config.NumberColumn("Retweets", width="small", format="%d"),
        "sentiment_score": st.column_config.ProgressColumn(
            "VADER Score", 
            help="Compound VADER score from -1.0 to 1.0",
            width="medium",
            format="%.3f",
            min_value=-1.0,
            max_value=1.0
        ),
        "sentiment_label": st.column_config.TextColumn("Classification", width="medium")
    },
    use_container_width=True,
    hide_index=True
)

st.markdown('<div class="footer">Pulse Sentiment Analytics Dashboard &copy; 2026. Built with Streamlit, Plotly, & SQLite.</div>', unsafe_allow_html=True)
