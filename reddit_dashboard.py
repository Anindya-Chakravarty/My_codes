import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="Reddit Scraper Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
    }
    .post-card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #FF4500;
        margin-bottom: 20px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .post-title {
        color: #1a1a1b;
        font-size: 18px;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .post-meta {
        color: #7c7c7c;
        font-size: 14px;
        margin-bottom: 10px;
    }
    .post-body {
        color: #1c1c1c;
        font-size: 15px;
        line-height: 1.5;
    }
    .similarity-badge {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 15px;
        font-size: 12px;
        font-weight: bold;
    }
    .high-similarity {
        background-color: #48bb78;
        color: white;
    }
    .medium-similarity {
        background-color: #ed8936;
        color: white;
    }
    .low-similarity {
        background-color: #fc8181;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    csv_path = 'reddit_scraped_posts.csv'
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        # Convert timestamp columns
        df['created_utc'] = pd.to_datetime(df['created_utc'])
        df['scraped_at'] = pd.to_datetime(df['scraped_at'])
        return df
    else:
        return None

def get_similarity_class(score):
    """Return CSS class based on similarity score"""
    if score >= 0.5:
        return "high-similarity"
    elif score >= 0.4:
        return "medium-similarity"
    else:
        return "low-similarity"

def get_similarity_label(score):
    """Return label based on similarity score"""
    if score >= 0.5:
        return "High Match"
    elif score >= 0.4:
        return "Medium Match"
    else:
        return "Low Match"

# Main app
def main():
    # Header
    st.title("🤖 Reddit Scraper Dashboard")
    st.markdown("---")

    # Load data
    df = load_data()

    if df is None or df.empty:
        st.error("❌ No data found! Please ensure 'reddit_scraped_posts.csv' exists in the project directory.")
        st.info("The dashboard is looking for the CSV file at: reddit_scraped_posts.csv")
        return

    # Sidebar filters
    st.sidebar.header("🔍 Filters")

    # Subreddit filter
    subreddits = df['subreddit'].unique()
    selected_subreddit = st.sidebar.multiselect(
        "Select Subreddit(s)",
        options=subreddits,
        default=subreddits
    )

    # Similarity score filter
    min_similarity = st.sidebar.slider(
        "Minimum Similarity Score",
        min_value=0.0,
        max_value=1.0,
        value=0.0,
        step=0.1
    )

    # Date range filter
    min_date = df['created_utc'].min().date()
    max_date = df['created_utc'].max().date()

    date_range = st.sidebar.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Apply filters
    filtered_df = df[
        (df['subreddit'].isin(selected_subreddit)) &
        (df['similarity_score'] >= min_similarity)
    ]

    if len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df['created_utc'].dt.date >= date_range[0]) &
            (filtered_df['created_utc'].dt.date <= date_range[1])
        ]

    # Metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📊 Total Posts", len(filtered_df))

    with col2:
        avg_score = filtered_df['score'].mean() if len(filtered_df) > 0 else 0
        st.metric("⭐ Avg Score", f"{avg_score:.1f}")

    with col3:
        avg_comments = filtered_df['num_comments'].mean() if len(filtered_df) > 0 else 0
        st.metric("💬 Avg Comments", f"{avg_comments:.1f}")

    with col4:
        avg_similarity = filtered_df['similarity_score'].mean() if len(filtered_df) > 0 else 0
        st.metric("🎯 Avg Similarity", f"{avg_similarity:.3f}")

    st.markdown("---")

    # Visualizations
    if len(filtered_df) > 0:
        # Create tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📈 Analytics", "📝 Posts", "🔥 Top Posts", "📊 Data Table"])

        with tab1:
            col1, col2 = st.columns(2)

            with col1:
                # Similarity score distribution
                st.subheader("Similarity Score Distribution")
                fig_similarity = px.histogram(
                    filtered_df,
                    x='similarity_score',
                    nbins=20,
                    title='Distribution of Similarity Scores',
                    labels={'similarity_score': 'Similarity Score', 'count': 'Number of Posts'},
                    color_discrete_sequence=['#FF4500']
                )
                fig_similarity.update_layout(showlegend=False)
                st.plotly_chart(fig_similarity, use_container_width=True)

                # Posts by subreddit
                st.subheader("Posts by Subreddit")
                subreddit_counts = filtered_df['subreddit'].value_counts()
                fig_subreddit = px.pie(
                    values=subreddit_counts.values,
                    names=subreddit_counts.index,
                    title='Distribution by Subreddit',
                    color_discrete_sequence=px.colors.sequential.RdBu
                )
                st.plotly_chart(fig_subreddit, use_container_width=True)

            with col2:
                # Score vs Similarity scatter plot
                st.subheader("Score vs Similarity")
                fig_scatter = px.scatter(
                    filtered_df,
                    x='similarity_score',
                    y='score',
                    size='num_comments',
                    color='subreddit',
                    hover_data=['title', 'author'],
                    title='Post Score vs Similarity Score',
                    labels={
                        'similarity_score': 'Similarity Score',
                        'score': 'Reddit Score',
                        'num_comments': 'Comments'
                    }
                )
                st.plotly_chart(fig_scatter, use_container_width=True)

                # Posts over time
                st.subheader("Posts Over Time")
                posts_by_date = filtered_df.groupby(filtered_df['created_utc'].dt.date).size().reset_index(name='count')
                fig_timeline = px.line(
                    posts_by_date,
                    x='created_utc',
                    y='count',
                    title='Posts Created Over Time',
                    labels={'created_utc': 'Date', 'count': 'Number of Posts'},
                    markers=True
                )
                fig_timeline.update_traces(line_color='#FF4500')
                st.plotly_chart(fig_timeline, use_container_width=True)

        with tab2:
            st.subheader("📝 All Posts")

            # Sort options
            sort_by = st.selectbox(
                "Sort by",
                ["Similarity Score (High to Low)", "Similarity Score (Low to High)",
                 "Reddit Score", "Comments", "Date (Newest)", "Date (Oldest)"]
            )

            # Apply sorting
            if sort_by == "Similarity Score (High to Low)":
                display_df = filtered_df.sort_values('similarity_score', ascending=False)
            elif sort_by == "Similarity Score (Low to High)":
                display_df = filtered_df.sort_values('similarity_score', ascending=True)
            elif sort_by == "Reddit Score":
                display_df = filtered_df.sort_values('score', ascending=False)
            elif sort_by == "Comments":
                display_df = filtered_df.sort_values('num_comments', ascending=False)
            elif sort_by == "Date (Newest)":
                display_df = filtered_df.sort_values('created_utc', ascending=False)
            else:
                display_df = filtered_df.sort_values('created_utc', ascending=True)

            # Display posts
            for idx, row in display_df.iterrows():
                similarity_class = get_similarity_class(row['similarity_score'])
                similarity_label = get_similarity_label(row['similarity_score'])

                post_html = f"""
                <div class="post-card">
                    <div class="post-title">{row['title']}</div>
                    <div class="post-meta">
                        r/{row['subreddit']} • Posted by u/{row['author']} •
                        {row['created_utc'].strftime('%Y-%m-%d %H:%M')} •
                        ⭐ {row['score']} • 💬 {row['num_comments']} comments
                        <br>
                        <span class="similarity-badge {similarity_class}">
                            {similarity_label}: {row['similarity_score']:.3f}
                        </span>
                    </div>
                    <div class="post-body">{row['body'] if pd.notna(row['body']) and row['body'] else '<i>No body text</i>'}</div>
                    <br>
                    <a href="{row['url']}" target="_blank" style="color: #0079d3; text-decoration: none;">🔗 View on Reddit</a>
                </div>
                """
                st.markdown(post_html, unsafe_allow_html=True)

        with tab3:
            st.subheader("🔥 Top Posts")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown("### Highest Similarity")
                top_similarity = filtered_df.nlargest(5, 'similarity_score')
                for idx, row in top_similarity.iterrows():
                    st.markdown(f"**{row['title']}**")
                    st.markdown(f"Score: {row['similarity_score']:.3f} | r/{row['subreddit']}")
                    st.markdown(f"[View Post]({row['url']})")
                    st.markdown("---")

            with col2:
                st.markdown("### Most Upvoted")
                top_score = filtered_df.nlargest(5, 'score')
                for idx, row in top_score.iterrows():
                    st.markdown(f"**{row['title']}**")
                    st.markdown(f"⭐ {row['score']} | r/{row['subreddit']}")
                    st.markdown(f"[View Post]({row['url']})")
                    st.markdown("---")

            with col3:
                st.markdown("### Most Discussed")
                top_comments = filtered_df.nlargest(5, 'num_comments')
                for idx, row in top_comments.iterrows():
                    st.markdown(f"**{row['title']}**")
                    st.markdown(f"💬 {row['num_comments']} comments | r/{row['subreddit']}")
                    st.markdown(f"[View Post]({row['url']})")
                    st.markdown("---")

        with tab4:
            st.subheader("📊 Raw Data")

            # Select columns to display
            columns = st.multiselect(
                "Select columns to display",
                options=df.columns.tolist(),
                default=['title', 'subreddit', 'author', 'score', 'num_comments', 'similarity_score', 'created_utc']
            )

            if columns:
                st.dataframe(
                    filtered_df[columns].sort_values('similarity_score', ascending=False),
                    use_container_width=True,
                    height=600
                )

                # Download button
                csv = filtered_df[columns].to_csv(index=False)
                st.download_button(
                    label="📥 Download Filtered Data as CSV",
                    data=csv,
                    file_name=f'reddit_posts_filtered_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
                    mime='text/csv'
                )
    else:
        st.warning("⚠️ No posts match the selected filters. Try adjusting your filter criteria.")

    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #7c7c7c; padding: 20px;'>
            <p>Reddit Scraper Dashboard | Last updated: {}</p>
            <p>Powered by Streamlit 🎈</p>
        </div>
        """.format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
