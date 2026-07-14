import os
from pathlib import Path

import streamlit as st

from recommendation import build_similarity_matrix, get_recommendations, load_movies

st.set_page_config(page_title="Movie Recommendation System", page_icon="🎬")


@st.cache_data(show_spinner=False)
def get_movie_data():
    data_path = Path(__file__).resolve().parent / "data" / "movies.csv"
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset not found at {data_path}")

    movies = load_movies(data_path)
    movies, cosine_sim = build_similarity_matrix(movies)
    return movies, cosine_sim


st.title("Movie Recommendation System")
st.caption("Content-based recommendations powered by title and genre similarity")

with st.sidebar:
    st.header("Controls")
    movies, _ = get_movie_data()
    query = st.text_input("Search movie title", value="", placeholder="Type to filter titles")
    titles = sorted(movies["title"].tolist())
    if query:
        titles = [t for t in titles if query.lower() in t.lower()]

    if not titles:
        st.warning("No titles match your search. Clear the search to see all movies.")

    selected_title = st.selectbox("Choose a movie", ["Select a movie", *titles])
    top_n = st.slider("Number of recommendations", min_value=3, max_value=20, value=5)
    st.info("Recommendations are ranked by similarity; selected movie is excluded.")

if selected_title == "Select a movie":
    st.info("Pick a movie from the sidebar to generate recommendations.")
    st.stop()

try:
    movies, cosine_sim = get_movie_data()
    recommendations = get_recommendations(selected_title, movies, cosine_sim, top_n=top_n)
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Selected movie", selected_title)
    with col2:
        st.metric("Recommendations", len(recommendations))

    st.dataframe(
        recommendations.style.format({"similarity_score": "{:.3f}"}),
        use_container_width=True,
        hide_index=True,
    )
except Exception as exc:
    st.error(f"Unable to load recommendations: {exc}")
