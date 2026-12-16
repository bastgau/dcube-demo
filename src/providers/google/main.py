"""GOOGLE CLOUD RUN ADAPTER: a Cloud Run service (not a function) running the FastAPI app."""

from http_api import create_app

app = create_app("cloud-run")
