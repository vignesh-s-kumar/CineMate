# Test log

Automated tests were executed locally with `pytest -q` after implementation.

| ID | Scenario | Expected result | Actual result | Status |
|---|---|---|---|---|
| T01 | Valid catalogue | Loads successfully | One-row valid fixture accepted | PASS |
| T02 | Empty CSV/dataframe | Clear validation error | `DatasetError` raised | PASS |
| T03 | Missing required column | Clear validation error | `DatasetError` raised | PASS |
| T04 | Duplicate movie IDs | Rejected | `DatasetError` raised | PASS |
| T05 | Invalid rating above 10 | Rejected | `DatasetError` raised | PASS |
| T06 | Invalid release year | Rejected | `DatasetError` raised | PASS |
| T07 | Tamil preference | Only Tamil rows returned | Language filter verified | PASS |
| T08 | Hindi preference | Only Hindi rows returned | Language filter verified | PASS |
| T09 | English preference | Only English rows returned | Language filter verified | PASS |
| T10 | Multiple favourite titles | Both catalogue favourites resolved | Two favourites resolved | PASS |
| T11 | Favourite absent from catalogue | Missing title reported | Missing title returned in metadata | PASS |
| T12 | Unusual mood | Graceful fallback without crash | Unusual mood flag set; results returned | PASS |
| T13 | Watched-title exclusion | Watched title omitted | Watched title absent from result | PASS |
| T14 | No matching movies | Empty result returned | Empty dataframe returned | PASS |
| T15 | Catalogue-only results | Every result ID belongs to input CSV; max five | Subset and limit assertions passed | PASS |
| T16 | Valid AI JSON | Parsed | JSON object parsed | PASS |
| T17 | JSON inside code fence | Parsed | Fenced JSON parsed | PASS |
| T18 | Invalid AI JSON | Rejected safely | `ValueError` raised | PASS |
| T19 | Missing Groq key | Empty key handled safely | Empty key returned | PASS |
| T20 | Dataset integrity | At least 150 rows, unique IDs/titles | 173 rows; unique IDs and titles | PASS |

**Latest automated result:** 20 passed. Python bytecode compilation also passed.

## Prompt improvement and re-test

One improvement is documented in `prompts/prompt_improvement.md`: the recommendation prompt now specifies a strict JSON schema, requires IDs from the provided shortlist only, forbids metadata changes, and limits plot detail to supplied summaries.

The automated JSON parsing and missing-key tests were rerun after implementation and passed. A live before/after LLM quality comparison was **not run** because no Groq API key was supplied; no live-model improvement claim is made.

## Not yet verified

- Live Groq API calls and account-specific model availability.
- Browser-based visual QA across devices.
- GitHub push and Streamlit Community Cloud deployment (requires the user's accounts).
