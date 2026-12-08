import os

from pyramid.config import Configurator
from pyramid.events import NewResponse
from pyramid.renderers import JSON


def add_cors_headers(event):
    event.response.headers.update(
        {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Origin, Content-Type, Accept, Authorization",
            "Access-Control-Max-Age": "1728000",
        }
    )


def _is_sqlite_or_testing(global_config, settings):
    ini_file = os.path.basename(str((global_config or {}).get("__file__", "")))
    database_url = str(settings.get("sqlalchemy.url", ""))
    return (
        ini_file == "testing.ini"
        or database_url.startswith("sqlite:")
        or "testing.sqlite" in database_url
        or settings.get("dbengine") is not None
    )


def main(global_config, **settings):
    """Create the Pyramid WSGI application."""
    if not _is_sqlite_or_testing(global_config, settings):
        from .models import get_database_url

        settings["sqlalchemy.url"] = get_database_url()

    with Configurator(settings=settings) as config:
        config.add_renderer("json", JSON(indent=2))
        config.add_subscriber(add_cors_headers, NewResponse)
        config.add_route("cors", "/{path:.*}", request_method="OPTIONS")
        config.include(".models")
        config.include(".routes")
        config.scan()
    return config.make_wsgi_app()
