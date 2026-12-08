"""
Movie Recommendation System - Flask Backend
=============================================
This is the "brain" of the project. It does 3 jobs:

1. LOAD the movie dataset (a CSV file with columns like title, overview,
   genres, cast, poster_url).
2. PREPROCESS it into a single "tags" column and turn those tags into
   numbers using TF-IDF (a way to represent text as vectors).
3. SERVE a small web API + web page. When the user searches for a movie,
   we compute cosine similarity between that movie and every other movie,
   then send back the top 5 closest matches.

This is called "CONTENT-BASED FILTERING" because we only look at the
CONTENT of the movies (overview, genres, cast) -- not what other users
liked. That's why it works even for a brand-new website with zero users.
"""

from flask import Flask, render_template, request, jsonify
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from difflib import get_close_matches
import os

# ---------------------------------------------------------------------------
# STEP 1: Create the Flask app
# ---------------------------------------------------------------------------
app = Flask(__name__)

# Path to the dataset. Swap this file for the full TMDB dataset from Kaggle
# (e.g. "tmdb_5000_movies.csv" merged with "tmdb_5000_credits.csv") if you
# want thousands of real movies instead of this small demo set.
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "movies.csv")


# ---------------------------------------------------------------------------
# STEP 2: Load + preprocess the dataset ONCE when the server starts
#         (doing this on every request would be slow)
# ---------------------------------------------------------------------------
def load_and_prepare_data(path):
    """Reads the CSV and builds the 'tags' column used for similarity."""
    df = pd.read_csv(path)

    # Make sure every column we need exists and has no missing (NaN) values,
    # since NaN would break the string-concatenation step below.
    for col in ["overview", "genres", "cast"]:
        if col not in df.columns:
            df[col] = ""
        df[col] = df[col].fillna("")

    if "poster_url" not in df.columns:
        df["poster_url"] = ""

    # TAGS = overview + genres + cast, all mashed into one text blob per
    # movie. This blob is what TF-IDF will read to measure similarity.
    df["tags"] = (
        df["overview"] + " " + df["genres"] + " " + df["cast"]
    ).str.lower()

    # A lowercase, no-space "search key" makes title lookup forgiving,
    # e.g. "inception" matches "Inception".
    df["title_lower"] = df["title"].str.lower()

    return df


def build_similarity_matrix(df):
    """
    Turns the 'tags' text into numeric vectors with TF-IDF, then computes
    the cosine similarity between every pair of movies.

    TF-IDF (Term Frequency - Inverse Document Frequency) scores each word
    by how important it is to a movie's tags, while ignoring very common
    words like "the" or "a" (stop words).

    Cosine similarity then measures the angle between two movies' vectors:
    the smaller the angle, the more similar the movies. Scores range from
    0 (completely different) to 1 (identical).
    """
    vectorizer = TfidfVectorizer(stop_words="english")
    tag_matrix = vectorizer.fit_transform(df["tags"])
    similarity = cosine_similarity(tag_matrix)
    return similarity


# Load data + build the similarity matrix once at startup.
movies_df = load_and_prepare_data(DATA_PATH)
similarity_matrix = build_similarity_matrix(movies_df)


# ---------------------------------------------------------------------------
# STEP 3: The core recommendation function
# ---------------------------------------------------------------------------
def recommend(title, top_n=5):
    """
    Given a movie title, returns the top_n most similar movies as a list
    of dicts (title, overview, poster_url, similarity score).

    If the exact title isn't found, we try a "fuzzy" match (handles small
    typos / different casing) before giving up.
    """
    query = title.strip().lower()

    if query in movies_df["title_lower"].values:
        matched_title = query
    else:
        # get_close_matches suggests the closest spelled title, e.g.
        # "inceptoin" -> "inception"
        close = get_close_matches(
            query, movies_df["title_lower"].tolist(), n=1, cutoff=0.6
        )
        if not close:
            return None  # Not found -> caller will show an error message
        matched_title = close[0]

    # Find the row index of the matched movie
    idx = movies_df.index[movies_df["title_lower"] == matched_title][0]

    # similarity_matrix[idx] is a list of similarity scores between this
    # movie and every other movie in the dataset.
    scores = list(enumerate(similarity_matrix[idx]))

    # Sort by score (highest first). We skip the first result because a
    # movie is always 100% similar to itself.
    scores = sorted(scores, key=lambda x: x[1], reverse=True)[1: top_n + 1]

    results = []
    for movie_idx, score in scores:
        row = movies_df.iloc[movie_idx]
        results.append({
            "title": row["title"],
            "overview": row["overview"],
            "poster_url": row["poster_url"],
            "score": round(float(score), 3),
        })

    return {
        "matched_title": movies_df.iloc[idx]["title"],
        "recommendations": results,
    }


# ---------------------------------------------------------------------------
# STEP 4: Routes (the URLs the website responds to)
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    """Renders the homepage with the search bar."""
    return render_template("index.html")


@app.route("/recommend", methods=["GET"])
def recommend_route():
    """
    API endpoint the frontend JavaScript calls, e.g.
    /recommend?title=Inception

    Returns JSON so the page can update WITHOUT a full reload.
    """
    title = request.args.get("title", "")

    if not title.strip():
        return jsonify({"error": "Please type a movie title."}), 400

    result = recommend(title)

    if result is None:
        return jsonify({
            "error": f'No movie found matching "{title}". Try another title.'
        }), 404

    return jsonify(result)


# ---------------------------------------------------------------------------
# STEP 5: Run the app
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Hosting sites (like Render) give the port through an environment
    # variable called PORT. Locally we fall back to 5000.
    port = int(os.environ.get("PORT", 5000))
    # debug=True only on your own computer, never on a public server.
    app.run(debug=os.environ.get("PORT") is None, host="0.0.0.0", port=port)
