import os
import html
from pathlib import Path
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from src.data_loader import load_movies, DatasetError
from src.recommender import shortlist_movies
from src.groq_client import get_api_key, map_mood_with_groq, explain_recommendations
from src.utils import fallback_explanation

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CSV = BASE_DIR / "data" / "movies.csv"
load_dotenv(BASE_DIR / ".env")

st.set_page_config(page_title="CineMate | Movie Recommendation Assistant",
                   page_icon="🎬", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: radial-gradient(circle at 12% 0%, #1c2b49 0, #0b1020 42%, #080c16 100%); }
.block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem; }
.hero { padding: 1.8rem 2rem; border: 1px solid #34415d; border-radius: 22px;
background: linear-gradient(120deg, rgba(38,61,105,.9), rgba(20,28,48,.88)); margin-bottom: 1.4rem; }
.hero h1 { margin: 0; font-size: 2.5rem; letter-spacing: -.04em; }
.hero p { color: #c5d0e4; margin: .5rem 0 0; }
.movie-card { background: linear-gradient(145deg,#18243b,#111a2b); border: 1px solid #34415d;
border-radius: 17px; padding: 1.15rem; min-height: 235px; margin-bottom: .7rem; }
.movie-card h3 { margin: .15rem 0 .4rem; font-size: 1.15rem; }
.meta { color: #aebbd1; font-size: .86rem; margin-bottom: .65rem; }
.reason { color: #e5ebf5; font-size: .94rem; }
.pill { display:inline-block; border:1px solid #53698f; color:#d7e5ff; padding:.18rem .55rem;
border-radius:999px; font-size:.75rem; margin: .1rem .15rem .2rem 0; }
section[data-testid="stSidebar"] { background: #0d1424; }
div.stButton > button[kind="primary"] { border-radius: 12px; font-weight: 650; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div style="font-size:.78rem;letter-spacing:.2em;color:#a9c4ff;font-weight:700">YOUR PERSONAL MOVIE DISCOVERY</div>
  <h1>🎬 CineMate</h1>
  <p>Tell us your mood, share a few favourites, and discover your next watch.</p>
</div>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def load_default_catalogue(path):
    return load_movies(path)

with st.sidebar:
    st.markdown("## 🎞️ Your movie taste")
    mood = st.selectbox("What's your mood?", [
        "feel-good", "thrilling", "romantic", "happy", "sad", "motivated",
        "adventurous", "mind-bending", "scared", "funny", "thoughtful", "relaxed"
    ])
    custom_mood = st.text_input("Or describe it in your own words", placeholder="e.g. something intense but inspiring")
    if custom_mood.strip():
        mood = custom_mood.strip()
    favourites_input = st.text_area("Movies you already love", placeholder="e.g. 96, Inception, 3 Idiots", height=90)
    language_options = ["Any", "Tamil", "Hindi", "English", "Malayalam", "Kannada", "Bengali", "Korean", "Japanese", "French", "Spanish"]
    language = st.selectbox("Preferred language", language_options)
    watched_input = st.text_area("Already watched (optional)", placeholder="Enter titles separated by commas", height=75)
    exclude_watched = st.checkbox("Exclude movies I've already watched", value=True)
    st.markdown("---")
    st.caption("Catalogue")
    uploaded = st.file_uploader("Upload your own movies.csv (optional)", type=["csv"])
    st.caption("Required columns: movie_id, title, language, genres, year, rating, plot")

try:
    if uploaded is not None:
        movies_df = load_movies(uploaded)
        catalogue_source = "Uploaded CSV"
    else:
        movies_df = load_default_catalogue(str(DEFAULT_CSV))
        catalogue_source = "Built-in sample catalogue"
except DatasetError as exc:
    st.error(f"Catalogue error: {exc}")
    st.stop()

st.caption(f"Using **{catalogue_source}** · {len(movies_df):,} movies · {movies_df['language'].nunique()} languages")
with st.expander("Preview movie catalogue"):
    st.dataframe(movies_df, use_container_width=True, hide_index=True)
    st.download_button("Download current catalogue", movies_df.to_csv(index=False).encode("utf-8"),
                       "movies.csv", "text/csv")

col_a, col_b = st.columns([1.5, 1])
with col_a:
    st.markdown("### Ready to find your next movie?")
    st.write("Your recommendations are ranked with Pandas first. Groq can then explain the shortlist; it cannot add titles.")
with col_b:
    st.info("🔒 Catalogue-only mode: every displayed title is checked against the uploaded CSV.")

if st.button("✨ Find my movies", type="primary", use_container_width=True):
    watched = [x.strip() for x in watched_input.split(",") if x.strip()]
    favourite_names = [x.strip() for x in favourites_input.split(",") if x.strip()]
    mood_genres_override = None
    api_key = get_api_key()
    ai_status = "AI explanations unavailable; using transparent local explanations."
    if api_key:
        try:
            mapped = map_mood_with_groq(mood, api_key=api_key)
            if mapped:
                mood_genres_override = mapped
            ai_status = "Groq API available."
        except Exception:
            ai_status = "Groq mood mapping failed; using built-in mood mapping."
    result, info = shortlist_movies(
        movies_df, mood, favourite_names, language, watched,
        exclude_watched=exclude_watched, top_n=5,
        preferred_mood_genres=mood_genres_override
    )
    st.session_state["recommendations"] = result
    st.session_state["recommendation_info"] = info
    st.session_state["mood"] = mood
    st.session_state["favourites"] = info["favourites_found"]
    st.session_state["ai_status"] = ai_status

if "recommendations" in st.session_state:
    result = st.session_state["recommendations"]
    info = st.session_state["recommendation_info"]
    mood = st.session_state["mood"]
    favourites = st.session_state["favourites"]
    st.markdown("---")
    st.markdown("## 🍿 Your recommendations")
    st.caption(st.session_state["ai_status"])
    if info["favourites_missing"]:
        st.warning("Not found in this catalogue: " + ", ".join(info["favourites_missing"]))
    if not favourites:
        st.info("No favourite titles were matched. Recommendations are based on mood and language.")
    if info["unusual_mood"]:
        st.info("That mood is unusual or unmapped. Showing the best available matches for your language preference.")
    if len(result) == 0:
        st.warning("No movies match these filters. Try another mood, choose Any language, or disable watched-title exclusion.")
    elif len(result) < 3:
        st.info(f"Only {len(result)} matching movie(s) were found. Showing what exists rather than filling the list with unrelated titles.")
    explanations = {}
    if not result.empty and get_api_key():
        try:
            with st.spinner("CineMate is writing your personalised explanations..."):
                explanations = explain_recommendations(result, mood, favourites)
        except Exception as exc:
            st.warning("Groq explanations could not be generated. Showing local explanations instead.")
    for start in range(0, len(result), 2):
        cols = st.columns(2)
        for col, (_, row) in zip(cols, result.iloc[start:start+2].iterrows()):
            movie_id = str(row["movie_id"])
            explanation = explanations.get(movie_id) or fallback_explanation(row, mood, favourites)
            genres_html = " ".join(f'<span class="pill">{html.escape(g.strip())}</span>' for g in str(row["genres"]).split("|"))
            with col:
                st.markdown(f"""
                <div class="movie-card">
                  <div style="color:#9bb8f5;font-size:.76rem;font-weight:700;letter-spacing:.12em">CINEMATE PICK · {movie_id}</div>
                  <h3>{html.escape(str(row['title']))}</h3>
                  <div class="meta">{int(row['year'])} · {html.escape(str(row['language']))} · ★ {float(row['rating']):.1f}/10</div>
                  {genres_html}
                  <p class="reason"><b>Why this fits:</b> {html.escape(str(explanation['reason']))}</p>
                  <p class="reason"><b>Why you may like it:</b> {html.escape(str(explanation['why_you_may_like_it']))}</p>
                </div>
                """, unsafe_allow_html=True)
                with st.expander("Catalogue plot summary"):
                    st.write(row["plot"])
    st.caption("Movie titles and catalogue facts come from the selected CSV. Ratings in the included demo catalogue are illustrative, not verified external ratings.")

st.markdown("---")
with st.expander("How CineMate works"):
    st.markdown("""
    1. **Pandas validates** the CSV schema and values.
    2. **Pandas identifies** genres from favourite titles and mood.
    3. **Pandas filters and ranks** candidates by mood overlap, favourite-genre overlap and the catalogue score.
    4. **Groq optionally explains** only the five shortlisted rows.
    5. **ID validation** ensures AI output cannot add an outside movie. If Groq is unavailable, local explanations are used.
    """)
st.caption("AI-09 · Movie Recommendation Assistant · Built with Streamlit, Pandas and Groq")
