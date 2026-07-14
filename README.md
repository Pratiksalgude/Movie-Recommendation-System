<<<<<<< HEAD
# Movie-Recommendation-System
A scalable, full-stack web application that delivers intelligent, personalized movie recommendations through a hybrid filtering engine. The system dynamically adapts to each user's interaction history, ratings, and preferences — providing increasingly accurate suggestions over time.
=======
# Movie Recommendation System

This project provides a content-based movie recommender that uses title and genre similarity to suggest related movies.

## Features
- Content-based recommendations using cosine similarity
- Streamlit web app for interactive exploration
- CLI entry point for quick usage
- Docker support for containerized deployment

## Run locally

### Install dependencies
```bash
pip install -r requirements.txt
```

### CLI
```bash
python recommendation.py --title "Inception" --top_n 5
```

### Streamlit app
```bash
streamlit run app.py
```

## Deploy to Streamlit Cloud
1. Push this repository to GitHub.
2. Sign in to Streamlit Cloud.
3. Create a new app pointing to the repository and the main file `app.py`.
4. Ensure the Python version is 3.12.

## Docker
```bash
docker build -t movie-recommender .
docker run -p 8501:8501 movie-recommender
```
>>>>>>> f44112a (Initial Movie Recommendation System)
