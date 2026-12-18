import pandas as pd
from src.data_loader import validate_movies
from src.recommender import shortlist_movies

def catalogue():
    rows = [
        ["1","Tamil Comedy","Tamil","Comedy|Drama",2020,8.0,"Plot"],
        ["2","Tamil Thriller","Tamil","Thriller|Crime",2021,8.5,"Plot"],
        ["3","Hindi Comedy","Hindi","Comedy|Family",2019,7.8,"Plot"],
        ["4","English SciFi","English","Sci-Fi|Adventure",2022,8.7,"Plot"],
        ["5","Tamil Romance","Tamil","Romance|Drama",2018,8.2,"Plot"],
        ["6","Tamil Action","Tamil","Action|Thriller",2023,8.1,"Plot"],
    ]
    return validate_movies(pd.DataFrame(rows, columns=["movie_id","title","language","genres","year","rating","plot"]))

def test_normal_thriller_recommendations():
    result, _ = shortlist_movies(catalogue(), "thrilling", language="Tamil")
    assert len(result) >= 1
    assert all("Thriller" in x for x in result.genres)

def test_tamil_language_filter():
    result, _ = shortlist_movies(catalogue(), "feel-good", language="Tamil")
    assert set(result.language) == {"Tamil"}

def test_hindi_language_filter():
    result, _ = shortlist_movies(catalogue(), "happy", language="Hindi")
    assert set(result.language) == {"Hindi"}

def test_english_language_filter():
    result, _ = shortlist_movies(catalogue(), "adventurous", language="English")
    assert set(result.language) == {"English"}

def test_multiple_favourites_resolved():
    _, info = shortlist_movies(catalogue(), "feel-good", favourite_titles="Tamil Comedy, Tamil Romance")
    assert len(info["favourites_found"]) == 2

def test_missing_favourite_reported():
    _, info = shortlist_movies(catalogue(), "feel-good", favourite_titles="Not in catalogue")
    assert info["favourites_missing"] == ["Not in catalogue"]

def test_unusual_mood_does_not_crash():
    result, info = shortlist_movies(catalogue(), "cosmic melancholy", language="Any")
    assert info["unusual_mood"] is True
    assert len(result) > 0

def test_watched_titles_excluded():
    result, _ = shortlist_movies(catalogue(), "feel-good", watched_titles=["Tamil Comedy"])
    assert "Tamil Comedy" not in set(result.title)

def test_no_match_returns_empty():
    result, _ = shortlist_movies(catalogue(), "thrilling", language="Hindi")
    assert result.empty

def test_results_are_catalogue_only_and_at_most_five():
    df = catalogue()
    result, _ = shortlist_movies(df, "feel-good", top_n=5)
    assert set(result.movie_id).issubset(set(df.movie_id))
    assert len(result) <= 5
