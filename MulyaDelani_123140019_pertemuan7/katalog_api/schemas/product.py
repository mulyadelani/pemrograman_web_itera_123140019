from marshmallow import Schema, fields, validate

from .category import CategorySchema


class ProductSchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    description = fields.String(
        allow_none=True, validate=validate.Length(max=500)
    )
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    sku = fields.String(required=True, validate=validate.Length(min=3, max=50))
    is_active = fields.Boolean()
    category_id = fields.Integer(required=True, validate=validate.Range(min=1))
    category = fields.Nested(CategorySchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ProductCreateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    description = fields.String(
        allow_none=True, validate=validate.Length(max=500)
    )
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    sku = fields.String(required=True, validate=validate.Length(min=3, max=50))
    category_id = fields.Integer(required=True, validate=validate.Range(min=1))


class ProductUpdateSchema(Schema):
    name = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(
        allow_none=True, validate=validate.Length(max=500)
    )
    price = fields.Float(validate=validate.Range(min=0.01))
    category_id = fields.Integer(validate=validate.Range(min=1))
    is_active = fields.Boolean()
