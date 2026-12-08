from pyramid.httpexceptions import (
    HTTPBadRequest,
    HTTPConflict,
    HTTPNoContent,
    HTTPNotFound,
)
from pyramid.view import view_config

from ..schemas.category import (
    CategoryCreateSchema,
    CategorySchema,
    CategoryUpdateSchema,
)
from ..services.category import CategoryService
from ..services.errors import DuplicateValueError, ResourceInUseError
from .helpers import json_object_body, validate_payload


@view_config(route_name="category_list", request_method="GET", renderer="json")
def list_categories(request):
    categories = CategoryService.get_all(request.dbsession)
    return {"categories": CategorySchema(many=True).dump(categories)}


@view_config(route_name="category_detail", request_method="GET", renderer="json")
def get_category(request):
    category = CategoryService.get_by_id(
        request.dbsession, int(request.matchdict["id"])
    )
    if category is None:
        return HTTPNotFound(json_body={"error": "Kategori tidak ditemukan."})
    return {"category": CategorySchema().dump(category)}


@view_config(route_name="category_list", request_method="POST", renderer="json")
def create_category(request):
    payload, error = json_object_body(request)
    if error:
        return error
    data, error = validate_payload(CategoryCreateSchema(), payload)
    if error:
        return error
    try:
        category = CategoryService.create(request.dbsession, data)
    except DuplicateValueError as error:
        return HTTPConflict(json_body={"error": str(error)})
    request.response.status = 201
    return {"category": CategorySchema().dump(category)}


@view_config(route_name="category_detail", request_method="PUT", renderer="json")
def update_category(request):
    category = CategoryService.get_by_id(
        request.dbsession, int(request.matchdict["id"])
    )
    if category is None:
        return HTTPNotFound(json_body={"error": "Kategori tidak ditemukan."})
    payload, error = json_object_body(request)
    if error:
        return error
    if not payload:
        return HTTPBadRequest(json_body={"error": "Isi minimal satu field."})
    data, error = validate_payload(CategoryUpdateSchema(), payload)
    if error:
        return error
    if not data:
        return HTTPBadRequest(json_body={"error": "Isi minimal satu field yang valid."})
    try:
        category = CategoryService.update(request.dbsession, category, data)
    except DuplicateValueError as error:
        return HTTPConflict(json_body={"error": str(error)})
    return {"category": CategorySchema().dump(category)}


@view_config(route_name="category_detail", request_method="DELETE")
def delete_category(request):
    category = CategoryService.get_by_id(
        request.dbsession, int(request.matchdict["id"])
    )
    if category is None:
        return HTTPNotFound(json_body={"error": "Kategori tidak ditemukan."})
    try:
        CategoryService.delete(request.dbsession, category)
    except ResourceInUseError as error:
        return HTTPConflict(json_body={"error": str(error)})
    return HTTPNoContent()
