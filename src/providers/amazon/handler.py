"""AWS LAMBDA ADAPTER: Mangum turns Function URL events into requests for the FastAPI app."""

from mangum import Mangum

from http_api import create_app

handler = Mangum(create_app("aws-lambda"), lifespan="off")
