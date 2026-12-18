# 🎬 CineMate — Movie Recommendation Assistant

A Streamlit-based movie recommendation assistant built for **T.I.M.E. Generative AI Mini-Project AI-09**. It uses Pandas to validate, filter and rank a movie catalogue, with optional Groq-powered mood mapping and personalised explanations.

> **Catalogue transparency:** `data/movies.csv` is a curated demonstration catalogue of 173 movie entries. Its movie metadata and short descriptions are supplied as a project sample. The `rating` column contains illustrative demo scores, **not verified IMDb or other external ratings**. Replace or enrich it with a properly licensed, attributed dataset before presenting the scores as sourced ratings.

## Features

- CSV upload and preview with schema/data validation.
- Mood-to-genre mapping (built-in mapping always available; optional Groq mapping).
- Favourite-movie genre matching.
- Language filtering and watched-title exclusion.
- Deterministic Pandas ranking and up to five recommendations.
- Optional Groq explanations linked to favourites.
- Strict catalogue-only enforcement using `movie_id` validation.
- Safe local explanation fallback when Groq is unavailable.
- Responsive Streamlit interface, tests and deployment configuration.

## Technology

Python · Streamlit · Pandas · Groq API · pytest

## Dataset

The included sample has 173 unique titles and these required columns:

| Column | Meaning |
|---|---|
| `movie_id` | Unique catalogue identifier |
| `title` | Movie title |
| `language` | Primary language label |
| `genres` | Pipe-separated genres |
| `year` | Release year |
| `rating` | Illustrative demo score out of 10 |
| `plot` | Short spoiler-conscious summary |

The sample is curated for demonstration and is not a verified ratings database. Confirm data accuracy and licensing before replacing or redistributing third-party datasets.

## Project structure

```text
movie-recommendation-assistant/
├── app.py
├── requirements.txt
├── README.md
├── test-log.md
├── .env.example
├── .gitignore
├── .streamlit/config.toml
├── data/movies.csv
├── prompts/
│   ├── mood_mapping.txt
│   ├── recommendation.txt
│   └── prompt_improvement.md
├── src/
│   ├── data_loader.py
│   ├── recommender.py
│   ├── groq_client.py
│   └── utils.py
└── tests/
    ├── test_data_loader.py
    ├── test_recommender.py
    └── test_groq_client.py
```

## Workflow

1. Load the built-in sample or user-uploaded CSV.
2. Validate required columns, unique IDs/titles, years and ratings.
3. Resolve favourite titles against the catalogue and collect their genres.
4. Map mood to genres using built-in rules; optionally ask Groq for a JSON genre mapping.
5. Use Pandas to filter language, favourites, watched titles and mood overlap.
6. Rank candidates with a deterministic score: mood genre overlap (4 points each), favourite genre overlap (2 points each), plus a small catalogue-score tie-breaker (0.15 × rating).
7. Send only the shortlist metadata to Groq for explanations.
8. Validate AI-returned IDs against the shortlist. Ignore unknown IDs and use local fallback explanations when needed.

**Critical rule:** The LLM never selects or invents the final movie catalogue. Every displayed recommendation is a row from the validated CSV. Fewer than three matches are shown honestly.

## Groq configuration

The app works without a Groq key using built-in mood mapping and local explanations.

1. Create a key at https://console.groq.com/keys.
2. For local use, copy `.env.example` to `.env` and set `GROQ_API_KEY`.
3. Optionally set `GROQ_MODEL` to a model currently available to your Groq account. The included default is configurable; check the Groq console for current model availability and account limits.
4. Never commit `.env` or Streamlit secrets.

For Streamlit Community Cloud, open **App → Settings → Secrets** and add:

```toml
GROQ_API_KEY = "your_actual_key"
GROQ_MODEL = "openai/gpt-oss-120b"
```

Use a model ID currently available to your account. Do not paste secrets into source code, README, issues or chat.

## Run locally

Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

The app opens at the local Streamlit address shown in the terminal.

## Tests

```bash
pytest -q
```

The automated tests cover dataset validation, Tamil/Hindi/English filtering, multiple and missing favourites, unusual moods, watched-title exclusion, empty results, catalogue-only output, JSON parsing and missing-key behavior. See [`test-log.md`](test-log.md) for executed results.

## Prompt engineering

Prompts are stored in `prompts/`. The recommendation prompt was improved with a strict JSON schema, shortlist-only `movie_id` rule, metadata immutability and spoiler limits. See [`prompts/prompt_improvement.md`](prompts/prompt_improvement.md).

A live before/after LLM quality comparison requires a configured Groq key and has not been claimed as completed in this package.

## Responsible AI

- No recommendation outside the shortlist can pass ID validation.
- Plot explanations are constrained to provided CSV summaries.
- Missing API credentials and API failures do not break core recommendations.
- Do not upload confidential or personal data.
- Dataset provenance and illustrative ratings are disclosed.

## GitHub

Create an empty repository on GitHub, then run these commands from this project folder:

```bash
git init
git add .
git commit -m "Build CineMate movie recommendation assistant"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own repository URL. Verify `.env` is not staged before pushing (`git status`).

## Deploy on Streamlit Community Cloud

1. Push this folder to GitHub.
2. Visit https://share.streamlit.io/ and connect GitHub.
3. Select your repository, branch `main`, and main file `app.py`.
4. Deploy the app.
5. Open app settings → Secrets and add the Groq TOML configuration above.
6. Reboot/redeploy, then test the public URL with and without a Groq key.

**Live app URL:** Add your actual Streamlit deployment URL here after deployment.

## Known limitations

- Sample catalogue scores are illustrative, not sourced ratings.
- Mood-to-genre mapping is intentionally simple and can be expanded.
- Groq model availability and rate limits can change; configure a currently supported model in secrets.
- The app has not been deployed to your GitHub or Streamlit accounts. Those account-authorised actions require your login.
