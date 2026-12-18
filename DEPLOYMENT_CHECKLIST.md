# Final deployment checklist

- [ ] Install dependencies and run `pytest -q`.
- [ ] Run `streamlit run app.py` and test the built-in catalogue.
- [ ] Test CSV upload, favourite lookup, language filter and watched exclusion.
- [ ] Add `GROQ_API_KEY` only to local `.env` or Streamlit Cloud Secrets.
- [ ] Confirm `.env` and `.streamlit/secrets.toml` are ignored by Git.
- [ ] Create GitHub repository and push this folder.
- [ ] Deploy `app.py` on Streamlit Community Cloud.
- [ ] Add current Groq model ID and key in Streamlit Secrets.
- [ ] Test the deployed public URL.
- [ ] Replace the README live URL placeholder with the actual deployed URL.
