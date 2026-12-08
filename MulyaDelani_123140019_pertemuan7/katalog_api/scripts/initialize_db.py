import sys

import transaction
from pyramid.paster import get_appsettings, setup_logging

from ..models import (
    Category,
    Product,
    get_database_url,
    get_engine,
    get_session_factory,
    get_tm_session,
)


def main():
    config_uri = sys.argv[1] if len(sys.argv) > 1 else "development.ini"
    setup_logging(config_uri)
    settings = get_appsettings(config_uri)
    settings["sqlalchemy.url"] = get_database_url()
    engine = get_engine(settings)
    session_factory = get_session_factory(engine)

    try:
        with transaction.manager:
            dbsession = get_tm_session(session_factory, transaction.manager)
            categories = [
                ("Fiksi", "Novel dan karya fiksi."),
                ("Teknologi", "Buku teknologi dan pemrograman."),
            ]
            for name, description in categories:
                category = dbsession.query(Category).filter_by(name=name).first()
                if category is None:
                    category = Category(name=name, description=description)
                    dbsession.add(category)
                    dbsession.flush()

                if name == "Fiksi":
                    seed_product = {
                        "name": "Laskar Pelangi",
                        "description": "Novel karya Andrea Hirata.",
                        "price": 85000,
                        "sku": "FIK-0001",
                    }
                else:
                    seed_product = {
                        "name": "Belajar Python",
                        "description": "Panduan dasar pemrograman Python.",
                        "price": 120000,
                        "sku": "TEK-0001",
                    }
                exists = (
                    dbsession.query(Product)
                    .filter_by(sku=seed_product["sku"])
                    .first()
                )
                if exists is None:
                    dbsession.add(Product(**seed_product, category_id=category.id))
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
