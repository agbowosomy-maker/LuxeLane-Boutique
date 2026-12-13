
import sentry_sdk

from decouple import config
from sentry_sdk.integrations.django import DjangoIntegration


def initialise_sentry():
    dsn = config("SENTRY_DSN", default="").strip()

    if not dsn:
        return

    environment = config(
        "SENTRY_ENVIRONMENT",
        default="development",
    )

    sample_rate = config(
        "SENTRY_TRACES_SAMPLE_RATE",
        default=0.0,
        cast=float,
    )

    sentry_sdk.init(
        dsn=dsn,
        integrations=[
            DjangoIntegration(),
        ],
        environment=environment,
        traces_sample_rate=sample_rate,

        # Restrict collection of sensitive information.
        data_collection={
            "user_info": False,
            "http_bodies": [],
            "graphql": {
                "document": False,
                "variables": False,
            },
            "gen_ai": {
                "inputs": False,
                "outputs": False,
            },
            "mcp": {
                "inputs": False,
                "outputs": False,
            },
            "database_query_data": False,
            "queues": False,
            "http_headers": {
                "request": {
                    "mode": "denylist",
                    "terms": [
                        "forwarded",
                        "-ip",
                        "remote-",
                        "via",
                        "-user",
                    ],
                },
            },
            "cookies": {
                "mode": "denylist",
                "terms": [
                    "forwarded",
                    "-ip",
                    "remote-",
                    "via",
                    "-user",
                ],
            },
            "url_query_params": {
                "mode": "denylist",
                "terms": [
                    "forwarded",
                    "-ip",
                    "remote-",
                    "via",
                    "-user",
                ],
            },
            "stack_frame_variables": {
                "mode": "denylist",
                "terms": [
                    "password",
                    "token",
                    "secret",
                    "authorization",
                    "api_key",
                ],
            },
        },
    )
