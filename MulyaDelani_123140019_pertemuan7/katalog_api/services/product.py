from sqlalchemy import select

from ..models import Product
from .errors import DuplicateValueError


class ProductService:
    @staticmethod
    def get_all(dbsession):
        return dbsession.scalars(
            select(Product)
            .where(Product.is_active.is_(True))
            .order_by(Product.id)
        ).all()

    @staticmethod
    def get_by_id(dbsession, product_id):
        return dbsession.get(Product, product_id)

    @staticmethod
    def create(dbsession, data):
        if dbsession.scalar(select(Product.id).where(Product.sku == data["sku"])):
            raise DuplicateValueError("SKU produk sudah digunakan.")
        product = Product(**data)
        dbsession.add(product)
        dbsession.flush()
        return product

    @staticmethod
    def update(dbsession, product, data):
        if "sku" in data:
            duplicate = dbsession.scalar(
                select(Product.id).where(
                    Product.sku == data["sku"], Product.id != product.id
                )
            )
            if duplicate:
                raise DuplicateValueError("SKU produk sudah digunakan.")
        for field, value in data.items():
            setattr(product, field, value)
        dbsession.flush()
        return product

    @staticmethod
    def delete(dbsession, product):
        product.is_active = False
        dbsession.flush()
