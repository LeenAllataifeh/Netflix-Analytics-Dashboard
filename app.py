
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. Page Configuration
# ==========================================

st.set_page_config(
    page_title="Netflix Analytics Dashboard",
    page_icon="🎬",
    layout="wide"
)

# ==========================================
# 2. Custom Dashboard Styling
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #141414;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #222222;
}

h1, h2, h3 {
    color: #E50914;
}

[data-testid="stMetric"] {
    background-color: #292929;
    padding: 20px;
    border-radius: 10px;
    border-left: 4px solid #E50914;
}

[data-testid="stMetricLabel"] {
    color: #CCCCCC !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] h2 {
    color: #FFFFFF !important;
}

.stMarkdown p {
    color: #CCCCCC;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 20px;
}

.stTabs [data-baseweb="tab"] {
    height: 50px;
    white-space: pre-wrap;
    background-color: #292929;
    border-radius: 5px;
    color: white;
}

.stTabs [aria-selected="true"] {
    background-color: #E50914;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. Load Dataset
# ==========================================

@st.cache_data
def load_data():

    data = pd.read_csv("netflix_titles.csv")

    data.columns = data.columns.str.strip()

    data["date_added"] = pd.to_datetime(
        data["date_added"],
        errors="coerce"
    )

    data["release_year"] = pd.to_numeric(
        data["release_year"],
        errors="coerce"
    )

    data["duration_value"] = pd.to_numeric(
        data["duration"].str.extract(r"(\d+)")[0],
        errors="coerce"
    )

    data["genre_list"] = data["listed_in"].fillna("").apply(
        lambda x: [
            genre.strip()
            for genre in x.split(",")
            if genre.strip()
        ]
    )

    return data


df = load_data()

# ==========================================
# 4. Dashboard Header
# ==========================================

st.title("🎬 NETFLIX ANALYTICS")
st.markdown(
    "### Interactive Movies & TV Shows Data Exploration"
)

st.caption(
    "Explore Netflix content, discover patterns, "
    "and analyze content characteristics."
)

st.divider()

# ==========================================
# 5. Sidebar Filters
# ==========================================

st.sidebar.title("🎛️ Dashboard Filters")

content_type = st.sidebar.selectbox(
    "Content Type",
    ["All", "Movie", "TV Show"]
)

min_year = int(df["release_year"].min())
max_year = int(df["release_year"].max())

year_range = st.sidebar.slider(
    "Release Year Range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# ==========================================
# 6. Apply Filters
# ==========================================

filtered_df = df[
    df["release_year"].between(
        year_range[0],
        year_range[1]
    )
].copy()

if content_type != "All":

    filtered_df = filtered_df[
        filtered_df["type"] == content_type
    ]

# ==========================================
# 7. KPI Metrics
# ==========================================

total_titles = len(filtered_df)

total_movies = len(
    filtered_df[filtered_df["type"] == "Movie"]
)

total_tv_shows = len(
    filtered_df[filtered_df["type"] == "TV Show"]
)

st.subheader("📊 Netflix Content Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Titles",
    f"{total_titles:,}"
)

col2.metric(
    "Movies",
    f"{total_movies:,}"
)

col3.metric(
    "TV Shows",
    f"{total_tv_shows:,}"
)

st.divider()

# ==========================================
# 8. Dashboard Tabs
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview",
    "🎭 Content Analysis",
    "🎞️ Movie Duration",
    "🔎 Dataset Explorer"
])

# ==========================================
# TAB 1: Overview
# ==========================================

with tab1:

    st.header("Netflix Content Overview")

    st.write(
        "Explore the distribution of Netflix titles "
        "and how content additions changed over time."
    )

    # Movies vs TV Shows

    type_counts = (
        filtered_df["type"]
        .value_counts()
        .reset_index()
    )

    type_counts.columns = ["Type", "Count"]

    fig1 = px.bar(
        type_counts,
        x="Type",
        y="Count",
        color="Type",
        text="Count",
        title="Movies vs TV Shows",
        color_discrete_map={
            "Movie": "#E50914",
            "TV Show": "#8B0000"
        }
    )

    fig1.update_layout(
        template="plotly_dark",
        xaxis_title="Content Type",
        yaxis_title="Number of Titles"
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    # Content Added Over Years

    year_df = filtered_df.dropna(
        subset=["date_added"]
    ).copy()

    year_df["Added Year"] = (
        year_df["date_added"].dt.year
    )

    year_counts = (
        year_df.groupby("Added Year")
        .size()
        .reset_index(name="Number of Titles")
    )

    fig2 = px.line(
        year_counts,
        x="Added Year",
        y="Number of Titles",
        markers=True,
        title="Netflix Content Added Over the Years"
    )

    fig2.update_traces(
        line_color="#E50914",
        line_width=3
    )

    fig2.update_layout(
        template="plotly_dark"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

# ==========================================
# TAB 2: Content Analysis
# ==========================================

with tab2:

    st.header("Content Analysis")

    st.write(
        "Analyze popular genres and content ratings "
        "within the selected dataset."
    )

    col1, col2 = st.columns(2)

    # Top Genres

    genre_data = filtered_df.explode(
        "genre_list"
    )

    genre_data["genre_list"] = (
        genre_data["genre_list"]
        .astype(str)
        .str.strip()
    )

    genre_data = genre_data[
        genre_data["genre_list"] != ""
    ]

    genre_counts = (
        genre_data["genre_list"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    genre_counts.columns = [
        "Genre",
        "Count"
    ]

    fig3 = px.bar(
        genre_counts,
        x="Count",
        y="Genre",
        orientation="h",
        color="Count",
        title="Top 10 Most Common Genres",
        color_continuous_scale="Reds"
    )

    fig3.update_layout(
        template="plotly_dark",
        yaxis={
            "categoryorder": "total ascending"
        }
    )

    col1.plotly_chart(
        fig3,
        use_container_width=True
    )

    # Content Ratings

    rating_counts = (
        filtered_df["rating"]
        .fillna("Not Specified")
        .value_counts()
        .reset_index()
    )

    rating_counts.columns = [
        "Rating",
        "Count"
    ]

    fig4 = px.bar(
        rating_counts,
        x="Rating",
        y="Count",
        color="Count",
        title="Content Rating Distribution",
        color_continuous_scale="Reds"
    )

    fig4.update_layout(
        template="plotly_dark",
        xaxis_tickangle=-45
    )

    col2.plotly_chart(
        fig4,
        use_container_width=True
    )

    # Release Year Distribution

    fig5 = px.histogram(
        filtered_df,
        x="release_year",
        nbins=30,
        title="Distribution of Content by Release Year",
        labels={
            "release_year": "Release Year"
        },
        color_discrete_sequence=["#E50914"]
    )

    fig5.update_layout(
        template="plotly_dark"
    )

    st.plotly_chart(
        fig5,
        use_container_width=True
    )

# ==========================================
# TAB 3: Movie Duration Analysis
# ==========================================

with tab3:

    st.header("🎞️ Movie Duration Explorer")

    st.write(
        "Explore movie duration patterns "
        "using interactive filters and visualizations."
    )

    st.caption(
        "Individual Analysis Component - "
        "Add your name and university ID here."
    )

    movies_df = filtered_df[
        filtered_df["type"] == "Movie"
    ].dropna(
        subset=["duration_value"]
    ).copy()

    if not movies_df.empty:

        # Duration Range Filter

        min_duration = int(
            movies_df["duration_value"].min()
        )

        max_duration = int(
            movies_df["duration_value"].max()
        )

        duration_range = st.slider(
            "Select Movie Duration Range (Minutes)",
            min_value=min_duration,
            max_value=max_duration,
            value=(min_duration, max_duration)
        )

        duration_filtered = movies_df[
            movies_df["duration_value"].between(
                duration_range[0],
                duration_range[1]
            )
        ].copy()

        # Rating Filter

        available_ratings = sorted(
            duration_filtered["rating"]
            .fillna("Not Specified")
            .unique()
        )

        selected_rating = st.selectbox(
            "Select Content Rating",
            ["All"] + list(available_ratings)
        )

        if selected_rating != "All":

            duration_filtered = duration_filtered[
                duration_filtered["rating"].fillna(
                    "Not Specified"
                ) == selected_rating
            ]

        # Duration KPIs

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Movies Analyzed",
            f"{len(duration_filtered):,}"
        )

        if not duration_filtered.empty:

            col2.metric(
                "Average Duration",
                f"{duration_filtered['duration_value'].mean():.1f} min"
            )

            col3.metric(
                "Median Duration",
                f"{duration_filtered['duration_value'].median():.0f} min"
            )

            # Histogram

            fig6 = px.histogram(
                duration_filtered,
                x="duration_value",
                nbins=30,
                title="Movie Duration Distribution",
                labels={
                    "duration_value": "Duration (Minutes)"
                },
                color_discrete_sequence=["#E50914"]
            )

            fig6.update_layout(
                template="plotly_dark"
            )

            st.plotly_chart(
                fig6,
                use_container_width=True
            )

            # Scatter Plot

            fig7 = px.scatter(
                duration_filtered,
                x="release_year",
                y="duration_value",
                color="rating",
                hover_data=["title"],
                title="Movie Duration vs Release Year",
                labels={
                    "release_year": "Release Year",
                    "duration_value": "Duration (Minutes)"
                }
            )

            fig7.update_layout(
                template="plotly_dark"
            )

            st.plotly_chart(
                fig7,
                use_container_width=True
            )

            st.subheader("Filtered Movies")

            st.dataframe(
                duration_filtered[
                    [
                        "title",
                        "release_year",
                        "rating",
                        "duration"
                    ]
                ],
                use_container_width=True
            )

        else:

            st.warning(
                "No movies match the selected filters."
            )

    else:

        st.warning(
            "No movies are available for the selected year range."
        )

# ==========================================
# TAB 4: Dataset Explorer
# ==========================================

with tab4:

    st.header("Netflix Dataset Explorer")

    st.write(
        "Search and explore the filtered Netflix dataset."
    )

    search_title = st.text_input(
        "Search by Title"
    )

    table_df = filtered_df.copy()

    if search_title:

        table_df = table_df[
            table_df["title"].str.contains(
                search_title,
                case=False,
                na=False
            )
        ]

    st.metric(
        "Matching Titles",
        f"{len(table_df):,}"
    )

    st.dataframe(
        table_df,
        use_container_width=True
    )

    st.download_button(
        label="Download Filtered Dataset",
        data=table_df.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="filtered_netflix_dataset.csv",
        mime="text/csv"
    )

# ==========================================
# Footer
# ==========================================

st.divider()

st.caption(
    "Netflix Data Exploration Project | "
    "Interactive Python Dashboard"
)
