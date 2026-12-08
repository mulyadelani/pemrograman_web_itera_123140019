def includeme(config):
    config.add_route("home", "/")
    config.add_route("category_list", "/api/v1/categories")
    config.add_route("category_detail", r"/api/v1/categories/{id:\d+}")
    config.add_route("product_list", "/api/v1/products")
    config.add_route("product_detail", r"/api/v1/products/{id:\d+}")
