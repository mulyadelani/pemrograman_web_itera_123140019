from pyramid.httpexceptions import HTTPNoContent
from pyramid.view import view_config


@view_config(route_name="cors")
def cors_options_view(request):
    return HTTPNoContent()
