"""Shared test helpers."""


def make_gql_response(data: dict) -> dict:
    """Wrap data in a GraphQL-style response envelope."""
    return {"data": data}


def make_gql_error(message: str) -> dict:
    """Wrap an error in a GraphQL-style response envelope."""
    return {"errors": [{"message": message}]}
