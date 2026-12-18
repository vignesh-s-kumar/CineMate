import re
import pandas as pd

MOOD_GENRES = {
    "feel-good": ["Comedy", "Family", "Romance"],
    "happy": ["Comedy", "Family", "Animation"],
    "romantic": ["Romance", "Drama", "Comedy"],
    "thrilling": ["Thriller", "Action", "Mystery", "Crime"],
    "thriller": ["Thriller", "Mystery", "Crime"],
    "scared": ["Horror", "Thriller"],
    "sad": ["Drama", "Romance"],
    "motivated": ["Drama", "Sport", "Adventure"],
    "adventurous": ["Adventure", "Action", "Fantasy"],
    "mind-bending": ["Sci-Fi", "Mystery", "Thriller"],
    "thoughtful": ["Drama", "Mystery"],
    "funny": ["Comedy"],
    "family": ["Family", "Animation", "Comedy"],
    "relaxed": ["Comedy", "Romance", "Drama"],
}

def split_genres(value):
    return {g.strip().casefold() for g in str(value).split("|") if g.strip()}

def resolve_favourites(df, favourite_titles):
    """Resolve comma-separated or iterable titles to catalogue rows (case-insensitive)."""
    if isinstance(favourite_titles, str):
        titles = [x.strip() for x in favourite_titles.split(",") if x.strip()]
    else:
        titles = [str(x).strip() for x in (favourite_titles or []) if str(x).strip()]
    lookup = {title.casefold(): row for _, row in df.iterrows() for title in [row["title"]]}
    found, missing = [], []
    for title in titles:
        row = lookup.get(title.casefold())
        if row is None:
            missing.append(title)
        else:
            found.append(row)
    return found, missing

def mood_genres(mood):
    key = str(mood or "").strip().casefold()
    if key in MOOD_GENRES:
        return MOOD_GENRES[key], False
    # Simple keyword fallback for free-text moods; no LLM is required for core filtering.
    for word, genres in MOOD_GENRES.items():
        if word in key:
            return genres, False
    return [], True

def shortlist_movies(df, mood, favourite_titles="", language="Any", watched_titles=None,
                     exclude_watched=True, top_n=5, preferred_mood_genres=None):
    """Pandas-based deterministic shortlist; every output row is from the input catalogue."""
    watched_titles = watched_titles or []
    favourites, missing_favourites = resolve_favourites(df, favourite_titles)
    fav_ids = {str(row["movie_id"]) for row in favourites}
    fav_genres = set().union(*(split_genres(row["genres"]) for row in favourites)) if favourites else set()
    mood_list, unusual_mood = mood_genres(mood)
    if preferred_mood_genres is not None:
        mood_list = list(preferred_mood_genres)
        unusual_mood = not bool(mood_list)
    mood_set = {g.casefold() for g in mood_list}
    watched_set = {str(x).casefold() for x in watched_titles}
    candidates = df.copy()
    candidates["_genre_set"] = candidates["genres"].map(split_genres)
    candidates["_id"] = candidates["movie_id"].astype(str)
    candidates["_title_key"] = candidates["title"].astype(str).str.casefold()
    if language and language != "Any":
        candidates = candidates[candidates["language"].str.casefold() == language.casefold()]
    candidates = candidates[~candidates["_id"].isin(fav_ids)]
    if exclude_watched:
        candidates = candidates[~candidates["_id"].str.casefold().isin(watched_set)]
        candidates = candidates[~candidates["_title_key"].isin(watched_set)]
    candidates = candidates.copy()
    candidates["mood_overlap"] = candidates["_genre_set"].map(lambda gs: len(gs & mood_set))
    candidates["favourite_overlap"] = candidates["_genre_set"].map(lambda gs: len(gs & fav_genres))
    # If the mood is unusual/unmapped, retain all language-eligible candidates and rank by favourite overlap/rating.
    if mood_set:
        candidates = candidates[candidates["mood_overlap"] > 0]
    candidates["score"] = (
        candidates["mood_overlap"] * 4.0
        + candidates["favourite_overlap"] * 2.0
        + candidates["rating"].astype(float) * 0.15
    )
    candidates = candidates.sort_values(
        ["score", "rating", "year", "title"], ascending=[False, False, False, True]
    )
    result = candidates.head(max(0, int(top_n))).drop(
        columns=["_genre_set", "_id", "_title_key", "mood_overlap", "favourite_overlap", "score"]
    )
    return result.reset_index(drop=True), {
        "favourites_found": [str(x["title"]) for x in favourites],
        "favourites_missing": missing_favourites,
        "mood_genres": mood_list,
        "unusual_mood": unusual_mood,
        "candidate_count": int(len(candidates)),
    }
