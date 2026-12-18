def fallback_explanation(row, mood, favourite_titles):
    genres = [g.strip() for g in str(row["genres"]).split("|") if g.strip()]
    mood_text = f" Its genres may suit your {mood} mood." if mood else ""
    reason = f"This {', '.join(genres[:3])} film matches the catalogue filters.{mood_text}"
    if favourite_titles:
        why = f"You liked {', '.join(favourite_titles[:2])}; this pick shares related genre themes."
    else:
        why = "This pick matches your selected mood and language preferences."
    return {"reason": reason, "why_you_may_like_it": why}
