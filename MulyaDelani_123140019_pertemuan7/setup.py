from setuptools import find_packages, setup


setup(
    name="katalog-buku-api",
    version="0.1.0",
    description="REST API katalog buku dengan Pyramid dan SQLAlchemy",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "katalog_api": [
            "alembic/*.py",
            "alembic/*.mako",
            "alembic/README",
            "alembic/versions/*.py",
        ]
    },
    install_requires=[
        "alembic>=1.13",
        "marshmallow>=3.19,<4",
        "psycopg2-binary>=2.9.10",
        "pyramid>=2.0.2",
        "pyramid_tm>=2.5",
        "python-dotenv>=1.0",
        "SQLAlchemy>=2.0.31",
        "transaction>=4.0",
        "waitress>=3.0",
        "zope.sqlalchemy>=3.1",
    ],
    extras_require={"testing": ["pytest>=7.4", "WebTest>=3.0"]},
    entry_points={
        "paste.app_factory": [
            "main = katalog_api:main",
        ],
    },
)
