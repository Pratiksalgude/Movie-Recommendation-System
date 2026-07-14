import pandas as pd

from recommendation import build_similarity_matrix, get_recommendations, load_movies


def test_title_matching_case_and_whitespace(tmp_path):
    movies_path = tmp_path / "movies.csv"
    pd.DataFrame(
        [
            {"title": " Inception ", "genres": "Sci-Fi|Thriller"},
            {"title": "Interstellar", "genres": "Sci-Fi|Adventure"},
            {"title": "The Matrix", "genres": "Sci-Fi|Action"},
        ]
    ).to_csv(movies_path, index=False)

    movies = load_movies(movies_path)
    movies, cosine_sim = build_similarity_matrix(movies)

    # lowercase and trimmed title should be accepted
    recommendations = get_recommendations("inception", movies, cosine_sim, top_n=2)
    assert "Inception" not in recommendations["title"].tolist()


def test_similarity_scores_are_descending(tmp_path):
    movies_path = tmp_path / "movies.csv"
    pd.DataFrame(
        [
            {"title": "A", "genres": "Action|Thriller"},
            {"title": "B", "genres": "Action|Thriller"},
            {"title": "C", "genres": "Comedy"},
            {"title": "D", "genres": "Drama"},
        ]
    ).to_csv(movies_path, index=False)

    movies = load_movies(movies_path)
    movies, cosine_sim = build_similarity_matrix(movies)
    recs = get_recommendations("A", movies, cosine_sim, top_n=3)

    scores = recs["similarity_score"].tolist()
    assert all(scores[i] >= scores[i + 1] for i in range(len(scores) - 1))
