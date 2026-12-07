# Brick 15: deployment

[Notebook](../notebooks/15_deployment_hosting.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/15_deployment_hosting.ipynb) · Files: [.streamlit/config.toml](../.streamlit/config.toml), [deploy/huggingface/](../deploy/huggingface)

**Big idea:** host the app for free and update it with a `git push`.

## What changed since the course was written

I checked the platforms' own docs in December 2026:

| Course says | Now |
|---|---|
| Streamlit is a built-in Spaces SDK | Deprecated on 2025-04-30; Streamlit apps use the Docker template ([changelog](https://huggingface.co/docs/hub/main/spaces-changelog)) |
| Spaces are "free forever, no credit card" | Gradio and Docker Spaces need a paid plan to create (PRO for personal accounts); only Static Spaces are free for everyone ([overview](https://huggingface.co/docs/hub/en/spaces-overview)) |
| Free CPU runs your app | Free CPU Basic Spaces sleep after 48 hours without visitors ([docs](https://huggingface.co/docs/huggingface_hub/package_reference/space_runtime)) |

So the twin deploys on **[Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud)**, which is free and deploys from GitHub. The Hugging Face Docker files are ready for anyone with PRO.

## Other things I changed

| Course | Mine | Why |
|---|---|---|
| `pip freeze > requirements.txt` | 2 packages: `streamlit`, `requests` | `pip freeze` listed 206 packages here; every extra one slows the build and can break it |
| pins `anthropic==0.8.0` | Groq over plain HTTP | very old release, and not what the twin uses |
| `enableCORS = false` | CORS on | Streamlit 1.68 warns this sends `Access-Control-Allow-Origin: *` and accepts WebSockets from any site |
| ask visitors for their API key | offline mode when there's no key | a visitor's key would be sent to my server |
| `git reset --hard` + `push --force` to roll back | `git revert` first | revert keeps history; force-push rewrites it |

## Exercises

1. **Hello World:** the 4 files (app, requirements, README with `sdk: docker` front matter, Dockerfile) are written and checked. The front matter parses, and the app greets by name under `AppTest`.
2. **Secrets:** `st.secrets` first, then environment variables, then offline mode. Tested both ways: no secret shows "offline", a secret shows "live". `.env` and `secrets.toml` are git-ignored.
3. **Performance:** an app that reloads the notes on every rerun, against the same app with `@st.cache_data`, over 4 interactions. Caching saved 1.2 s: only the first run pays the loading cost. Pagination shows one notes section per page.
4. **Full deployment:** a readiness check that runs against the repo: entrypoint, small requirements, no secrets file or key-shaped strings committed, CORS on, app runs offline, mobile screenshots, and all tests passing. **8/8.**

I couldn't build the Docker image here (no Docker daemon), so I ran the Dockerfile's start command in a clean environment with only `app/requirements.txt` installed. The app started and `/_stcore/health` answered `ok`.

## Deploy the twin (free)

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
2. **Create app:** repo `NaomiKwamboka0/digitaltwin`, branch `main`, file `app/streamlit_app.py`.
3. **Advanced settings → Secrets:** `GROQ_API_KEY = "..."` (optional; without it the app runs offline).
4. **Deploy.** Each push to `main` redeploys.

**Bandwidth:** a first visit downloads 91 files, about 3 MB before compression (measured at phone size). For people on slow or expensive data, WhatsApp is the better door.
