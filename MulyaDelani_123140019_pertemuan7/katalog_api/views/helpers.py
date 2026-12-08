from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest


def json_object_body(request):
    try:
        payload = request.json_body
    except ValueError:
        return None, HTTPBadRequest(
            json_body={"errors": {"body": ["Payload harus berupa JSON yang valid."]}}
        )

    if not isinstance(payload, dict):
        return None, HTTPBadRequest(
            json_body={"errors": {"body": ["Payload JSON harus berupa object."]}}
        )
    return payload, None


def validate_payload(schema, payload):
    try:
        return schema.load(payload), None
    except ValidationError as error:
        return None, HTTPBadRequest(json_body={"errors": error.messages})
