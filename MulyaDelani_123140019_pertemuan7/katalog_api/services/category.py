from sqlalchemy import select

from ..models import Category, Product
from .errors import DuplicateValueError, ResourceInUseError


class CategoryService:
    @staticmethod
    def get_all(dbsession):
        return dbsession.scalars(select(Category).order_by(Category.id)).all()

    @staticmethod
    def get_by_id(dbsession, category_id):
        return dbsession.get(Category, category_id)

    @staticmethod
    def create(dbsession, data):
        if dbsession.scalar(select(Category.id).where(Category.name == data["name"])):
            raise DuplicateValueError("Nama kategori sudah digunakan.")
        category = Category(**data)
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def update(dbsession, category, data):
        if "name" in data:
            duplicate = dbsession.scalar(
                select(Category.id).where(
                    Category.name == data["name"], Category.id != category.id
                )
            )
            if duplicate:
                raise DuplicateValueError("Nama kategori sudah digunakan.")
        for field, value in data.items():
            setattr(category, field, value)
        dbsession.flush()
        return category

    @staticmethod
    def delete(dbsession, category):
        has_products = dbsession.scalar(
            select(Product.id).where(Product.category_id == category.id).limit(1)
        )
        if has_products:
            raise ResourceInUseError(
                "Kategori tidak dapat dihapus selama masih memiliki produk."
            )
        dbsession.delete(category)
        dbsession.flush()
