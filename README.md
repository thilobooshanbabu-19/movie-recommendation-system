# 🎬 CineMatch — Movie Recommendation System

A beginner-friendly, content-based movie recommender built with **Flask**,
**pandas**, **scikit-learn**, **HTML/CSS/JS**, and **Bootstrap**.

## How it works (in one sentence)
It converts each movie's overview + genres + cast into a "tags" string,
turns those tags into numbers with **TF-IDF**, then measures how close two
movies are using **cosine similarity** — the 5 closest movies to your
search become the recommendations.

## Project structure
```
movie-recommender/
├── app.py                # Flask backend + recommendation logic
├── requirements.txt      # Python dependencies
├── data/
│   └── movies.csv        # Sample dataset (24 movies) — swap for full TMDB data
├── templates/
│   └── index.html        # Homepage (search bar + results)
└── static/
    ├── style.css          # Styling
    └── script.js           # Connects the search bar to the backend
```

## Running it locally
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the server
python app.py

# 3. Open your browser
http://127.0.0.1:5000
```

## Using the real TMDB dataset
This project ships with a small 24-movie sample so it runs instantly with
no setup. To use the real thing:
1. Download `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv` from Kaggle
   ("TMDB 5000 Movie Dataset").
2. Merge them on `id`/`movie_id`, and create columns named exactly
   `title`, `overview`, `genres`, `cast`, `poster_url` (genres/cast in
   TMDB's dataset are JSON strings — you'll need to parse them into plain
   space-separated text, e.g. with `ast.literal_eval` + a list comprehension).
3. Save the result as `data/movies.csv`, replacing the sample file.
4. (Optional) For real poster images, sign up for a free TMDB API key and
   build URLs like `https://image.tmdb.org/t/p/w500/<poster_path>`.

## Talking points for your presentation

**Why content-based filtering?**
It only needs information about the movies themselves (overview, genres,
cast) — not a history of user ratings. That makes it simple to implement
and it works immediately, even for a brand-new site with zero users.

**Limitations**
- *Cold start problem*: it can't use any information about what *you*
  personally like — it only compares movies to each other, not to your
  taste profile.
- It doesn't adapt over time. Recommendations for "Inception" will always
  be the same, regardless of what you've watched or rated before.
- Quality depends entirely on how rich the text (overview/genres/cast) is.

**Future scope**
- Add **collaborative filtering** (recommend based on what similar users
  liked) once the site has real user ratings.
- Combine both into a **hybrid model** for better accuracy.
- Add user accounts, watch history, and a "star rating" feature to
  personalize results over time.

**Demo script**
1. Type "Inception" → get back Shutter Island, Memento, Interstellar, etc.
   (all mind-bending / sci-fi-adjacent films — shows the tags are working).
2. Type a typo like "Inceptoin" → still resolves correctly (fuzzy match).
3. Type a nonsense title → shows the friendly error + "Try Again" button.
