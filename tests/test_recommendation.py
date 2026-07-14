import pandas as pd
import pytest

from recommendation import build_similarity_matrix, get_recommendations, load_movies


def test_recommendations_return_distinct_movies(tmp_path):
    movies_path = tmp_path / 'movies.csv'
    pd.DataFrame(
        [
            {'title': 'Inception', 'genres': 'Sci-Fi|Thriller'},
            {'title': 'Interstellar', 'genres': 'Sci-Fi|Adventure'},
            {'title': 'The Matrix', 'genres': 'Sci-Fi|Action'},
            {'title': 'The Dark Knight', 'genres': 'Action|Crime'},
        ]
    ).to_csv(movies_path, index=False)

    movies = load_movies(movies_path)
    movies, cosine_sim = build_similarity_matrix(movies)
    recommendations = get_recommendations('Inception', movies, cosine_sim, top_n=3)

    assert 'Inception' not in recommendations['title'].tolist()
    assert len(recommendations) == 3
    assert recommendations['title'].tolist() == ['Interstellar', 'The Matrix', 'The Dark Knight']


def test_recommendations_require_positive_top_n(tmp_path):
    movies_path = tmp_path / 'movies.csv'
    pd.DataFrame(
        [
            {'title': 'Inception', 'genres': 'Sci-Fi|Thriller'},
            {'title': 'Interstellar', 'genres': 'Sci-Fi|Adventure'},
        ]
    ).to_csv(movies_path, index=False)

    movies = load_movies(movies_path)
    movies, cosine_sim = build_similarity_matrix(movies)

    with pytest.raises(ValueError, match='positive'):
        get_recommendations('Inception', movies, cosine_sim, top_n=0)
