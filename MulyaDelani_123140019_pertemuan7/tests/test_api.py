def test_category_create_and_list(test_app):
    response = test_app.post_json(
        "/api/v1/categories",
        {"name": "Fiksi", "description": "Novel dan cerita."},
        status=201,
    )
    category_id = response.json["category"]["id"]
    assert response.json["category"]["name"] == "Fiksi"

    listing = test_app.get("/api/v1/categories")
    assert listing.json["categories"][0]["id"] == category_id

    updated = test_app.put_json(
        f"/api/v1/categories/{category_id}", {"name": "Drama"}, status=200
    )
    assert updated.json["category"]["name"] == "Drama"
    test_app.delete(f"/api/v1/categories/{category_id}", status=204)
    test_app.get(f"/api/v1/categories/{category_id}", status=404)


def test_product_create_detail_and_soft_delete(test_app):
    category = test_app.post_json(
        "/api/v1/categories", {"name": "Teknologi"}, status=201
    ).json["category"]
    product = test_app.post_json(
        "/api/v1/products",
        {
            "name": "Belajar Python",
            "description": "Dasar Python.",
            "price": 100000,
            "sku": "TEK-001",
            "category_id": category["id"],
        },
        status=201,
    ).json["product"]

    detail = test_app.get(f"/api/v1/products/{product['id']}")
    assert detail.json["product"]["category"]["name"] == "Teknologi"
    updated = test_app.put_json(
        f"/api/v1/products/{product['id']}",
        {"name": "Python Praktis", "price": 110000},
    )
    assert updated.json["product"]["name"] == "Python Praktis"
    assert updated.json["product"]["price"] == 110000
    test_app.delete(f"/api/v1/products/{product['id']}", status=204)
    test_app.get(f"/api/v1/products/{product['id']}", status=404)
    assert test_app.get("/api/v1/products").json["products"] == []


def test_invalid_product_payload_returns_validation_errors(test_app):
    response = test_app.post_json(
        "/api/v1/products",
        {"name": "X", "price": -1, "sku": "a", "category_id": 1},
        status=400,
    )
    assert "errors" in response.json


def test_category_with_products_cannot_be_deleted(test_app):
    category = test_app.post_json(
        "/api/v1/categories", {"name": "Sains"}, status=201
    ).json["category"]
    test_app.post_json(
        "/api/v1/products",
        {
            "name": "Fisika Dasar",
            "price": 75000,
            "sku": "SAI-001",
            "category_id": category["id"],
        },
        status=201,
    )

    response = test_app.delete(
        f"/api/v1/categories/{category['id']}", status=409
    )
    assert "Kategori tidak dapat dihapus" in response.json["error"]


def test_options_preflight_returns_cors_headers(test_app):
    response = test_app.options("/api/v1/products", status=204)
    assert response.headers["Access-Control-Allow-Origin"] == "*"
