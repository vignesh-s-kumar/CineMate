# Prompt improvement record

## Original prompt
The initial explanation instruction asked for a short reason and a connection to favourites.

## One improvement
The revised `recommendation.txt` adds a strict JSON schema, requires `movie_id` values to come only from the supplied shortlist, forbids changes to catalogue metadata, and limits plot detail to the supplied summary.

## Re-test method
Run `pytest -q` and manually inspect five returned explanations when five candidates are available. The automated suite verifies that malformed or out-of-shortlist AI identifiers cannot enter the displayed result mapping.

## Result
This is a prompt-level safety improvement. No comparative live-model quality claim is made here because a live Groq API key was not supplied; the deterministic validation and fallback tests are executable locally.
