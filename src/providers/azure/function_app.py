"""AZURE FUNCTIONS ADAPTER: runs the FastAPI app (package `http_api`) as an Azure function."""

import azure.functions as func

from http_api import create_app

web = create_app("azure-functions")
app = func.AsgiFunctionApp(app=web, http_auth_level=func.AuthLevel.ANONYMOUS)
