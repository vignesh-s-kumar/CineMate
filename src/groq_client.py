import json
import os
from pathlib import Path

def get_api_key():
    """Read key from Streamlit secrets first, then environment."""
    try:
        import streamlit as st
        key = st.secrets.get("GROQ_API_KEY", "")
        if key:
            return str(key)
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "")

def _extract_json(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\\n", 1)[-1]
        if text.endswith("```"):
            text = text[:-3]
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("AI did not return a JSON object.")
    return json.loads(text[start:end + 1])

def map_mood_with_groq(mood, api_key=None, model=None):
    key = api_key or get_api_key()
    if not key:
        return None
    from groq import Groq
    model = model or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    prompt = (
        "Map the user's mood to 1-4 broad movie genres. Return JSON only: "
        '{"genres":["Genre"]}. Use only genre labels such as Action, Adventure, '
        'Animation, Comedy, Crime, Drama, Family, Fantasy, History, Horror, '
        'Mystery, Music, Romance, Sci-Fi, Sport, Thriller, War, Western. '
        "If unclear, return {\"genres\":[]}."
        "\\nMood: " + str(mood)[:120]
    )
    response = Groq(api_key=key).chat.completions.create(
    model=model,
    temperature=0.1,
    max_tokens=200,
    response_format={"type": "json_object"},
    messages=[
        {
            "role": "system",
            "content": "You are a movie genre classifier. Always return a valid JSON object with a genres array."
        },
        {
            "role": "user",
            "content": prompt
        }
    ]
)

    data = _extract_json(response.choices[0].message.content)
    if not isinstance(data.get("genres"), list):
        raise ValueError("Invalid mood mapping format.")
    allowed = {"action","adventure","animation","comedy","crime","drama","family",
               "fantasy","history","horror","mystery","music","romance","sci-fi",
               "sport","thriller","war","western"}
    genres = [str(g) for g in data["genres"] if str(g).casefold() in allowed][:4]
    return genres

def explain_recommendations(shortlist, mood, favourites, api_key=None, model=None):
    """Return explanations keyed only by movie_id from the provided shortlist."""
    key = api_key or get_api_key()
    if not key or shortlist.empty:
        return {}
    from groq import Groq
    model = model or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    rows = shortlist[["movie_id", "title", "language", "genres", "plot"]].to_dict("records")
    payload = {"mood": str(mood)[:100], "favourites": list(favourites)[:10], "shortlisted_movies": rows}
    prompt_path = Path(__file__).resolve().parents[1] / "prompts" / "recommendation.txt"
    instructions = prompt_path.read_text(encoding="utf-8")
    response = Groq(api_key=key).chat.completions.create(
    model=model,
    temperature=0.3,
    max_tokens=900,
    response_format={"type": "json_object"},
    messages=[
        {"role": "system", "content": instructions},
        {
            "role": "user",
            "content": json.dumps(payload, ensure_ascii=False)
        }
    ]
)
    data = _extract_json(response.choices[0].message.content)
    allowed_ids = set(shortlist["movie_id"].astype(str))
    output = {}
    for item in data.get("recommendations", []):
        if not isinstance(item, dict):
            continue
        movie_id = str(item.get("movie_id", ""))
        if movie_id in allowed_ids:
            output[movie_id] = {
                "reason": str(item.get("reason", ""))[:240],
                "why_you_may_like_it": str(item.get("why_you_may_like_it", ""))[:300],
            }
    return output
