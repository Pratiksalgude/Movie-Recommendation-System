import argparse
import re
from pathlib import Path

import pandas as pd  # type: ignore[import]
try:
    from sklearn.feature_extraction.text import CountVectorizer  # type: ignore[import]
    from sklearn.metrics.pairwise import cosine_similarity  # type: ignore[import]
except Exception as exc:  # pragma: no cover - fallback import error
    raise ImportError(
        "scikit-learn is required to run this script. Install it with 'pip install scikit-learn'."
    ) from exc

REQUIRED_COLUMNS = {"title", "genres"}


def load_movies(movies_csv):
    """Load and validate movie metadata from a CSV file."""
    movies_path = Path(movies_csv)
    if not movies_path.exists():
        raise FileNotFoundError(f"Movies file not found: {movies_path}")

    movies = pd.read_csv(movies_path)
    missing_columns = REQUIRED_COLUMNS.difference(movies.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    if movies.empty:
        raise ValueError("Movie dataset is empty.")

    movies = movies.copy()
    movies["title"] = movies["title"].fillna("").astype(str).str.strip()
    movies["genres"] = movies["genres"].fillna("").astype(str).str.strip()
    movies = movies[movies["title"].ne("")].copy()

    if movies.empty:
        raise ValueError("Movie dataset has no usable titles.")

    return movies.reset_index(drop=True)


def clean_text(text):
    if pd.isna(text):
        return ""
    if not isinstance(text, str):
        text = str(text)

    text = text.lower()
    text = re.sub(r"\|", " ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def create_soup(df):
    df = df.copy()
    df["title_clean"] = df["title"].apply(clean_text)
    df["genres_clean"] = df["genres"].apply(clean_text)
    df["soup"] = df["title_clean"] + " " + df["genres_clean"]
    return df


def build_similarity_matrix(movies):
    movies = create_soup(movies)
    vectorizer = CountVectorizer(stop_words="english")
    count_matrix = vectorizer.fit_transform(movies["soup"])
    cosine_sim = cosine_similarity(count_matrix, count_matrix)
    return movies, cosine_sim


def get_recommendations(title, movies, cosine_sim, top_n=10):
    if top_n <= 0:
        raise ValueError("top_n must be a positive integer.")

    normalized_title = title.strip().lower()
    indices = pd.Series(movies.index, index=movies["title"].str.lower()).drop_duplicates()

    if normalized_title not in indices:
        raise ValueError(f"Movie '{title}' not found in movie dataset.")

    idx = indices[normalized_title]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda item: (item[1], -item[0]), reverse=True)
    similar_scores = [score for score in sim_scores if score[0] != idx]
    selected_scores = similar_scores[:top_n]

    movie_indices = [item[0] for item in selected_scores]
    recommendations = movies.iloc[movie_indices][["title", "genres"]].copy()
    recommendations.insert(2, "similarity_score", [round(item[1], 3) for item in selected_scores])
    return recommendations.reset_index(drop=True)


def main():
    default_movies = Path(__file__).resolve().parent / "data" / "movies.csv"
    parser = argparse.ArgumentParser(description="Simple movie recommendation system.")
    parser.add_argument(
        "--movies",
        default=str(default_movies),
        help="Path to movies CSV file with columns title and genres.",
    )
    parser.add_argument("--title", required=True, help="Movie title to get recommendations for.")
    parser.add_argument("--top_n", type=int, default=10, help="Number of recommendations to return.")
    args = parser.parse_args()

    movies = load_movies(args.movies)
    movies, cosine_sim = build_similarity_matrix(movies)
    recommendations = get_recommendations(args.title, movies, cosine_sim, top_n=args.top_n)
    print(recommendations.to_string(index=False))


if __name__ == "__main__":
    main()
