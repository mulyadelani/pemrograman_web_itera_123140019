from pyramid.httpexceptions import (
    HTTPBadRequest,
    HTTPConflict,
    HTTPNoContent,
    HTTPNotFound,
)
from pyramid.view import view_config

from ..models import Category
from ..schemas.product import (
    ProductCreateSchema,
    ProductSchema,
    ProductUpdateSchema,
)
from ..services.errors import DuplicateValueError
from ..services.product import ProductService
from .helpers import json_object_body, validate_payload


@view_config(route_name="product_list", request_method="GET", renderer="json")
def list_products(request):
    products = ProductService.get_all(request.dbsession)
    return {"products": ProductSchema(many=True).dump(products)}


@view_config(route_name="product_detail", request_method="GET", renderer="json")
def get_product(request):
    product = ProductService.get_by_id(
        request.dbsession, int(request.matchdict["id"])
    )
    if product is None or not product.is_active:
        return HTTPNotFound(json_body={"error": "Produk tidak ditemukan."})
    return {"product": ProductSchema().dump(product)}


@view_config(route_name="product_list", request_method="POST", renderer="json")
def create_product(request):
    payload, error = json_object_body(request)
    if error:
        return error
    data, error = validate_payload(ProductCreateSchema(), payload)
    if error:
        return error
    if request.dbsession.get(Category, data["category_id"]) is None:
        return HTTPBadRequest(
            json_body={"errors": {"category_id": ["Kategori tidak ditemukan."]}}
        )
    try:
        product = ProductService.create(request.dbsession, data)
    except DuplicateValueError as error:
        return HTTPConflict(json_body={"error": str(error)})
    request.response.status = 201
    return {"product": ProductSchema().dump(product)}


@view_config(route_name="product_detail", request_method="PUT", renderer="json")
def update_product(request):
    product = ProductService.get_by_id(
        request.dbsession, int(request.matchdict["id"])
    )
    if product is None or not product.is_active:
        return HTTPNotFound(json_body={"error": "Produk tidak ditemukan."})
    payload, error = json_object_body(request)
    if error:
        return error
    if not payload:
        return HTTPBadRequest(json_body={"error": "Isi minimal satu field."})
    data, error = validate_payload(ProductUpdateSchema(), payload)
    if error:
        return error
    if not data:
        return HTTPBadRequest(json_body={"error": "Isi minimal satu field yang valid."})
    if "category_id" in data and request.dbsession.get(
        Category, data["category_id"]
    ) is None:
        return HTTPBadRequest(
            json_body={"errors": {"category_id": ["Kategori tidak ditemukan."]}}
        )
    try:
        product = ProductService.update(request.dbsession, product, data)
    except DuplicateValueError as error:
        return HTTPConflict(json_body={"error": str(error)})
    return {"product": ProductSchema().dump(product)}


@view_config(route_name="product_detail", request_method="DELETE")
def delete_product(request):
    product = ProductService.get_by_id(
        request.dbsession, int(request.matchdict["id"])
    )
    if product is None or not product.is_active:
        return HTTPNotFound(json_body={"error": "Produk tidak ditemukan."})
    ProductService.delete(request.dbsession, product)
    return HTTPNoContent()
