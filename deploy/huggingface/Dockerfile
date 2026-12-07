# Hugging Face Space (Docker SDK) for the twin's web app.
# Streamlit is no longer a built-in Spaces SDK (deprecated 2025-04-30), so Streamlit apps run in Docker.
FROM python:3.12-slim

# Spaces run containers as user 1000
RUN useradd -m -u 1000 user
WORKDIR /home/user/app

COPY --chown=user app/requirements.txt app/requirements.txt
RUN pip install --no-cache-dir -r app/requirements.txt

COPY --chown=user app app
COPY --chown=user twin twin
COPY --chown=user .streamlit .streamlit

USER user
EXPOSE 8501
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
