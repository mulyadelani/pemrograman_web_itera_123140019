class DuplicateValueError(Exception):
    """Raised when a unique business value is already in use."""


class ResourceInUseError(Exception):
    """Raised when a resource cannot be deleted while it is referenced."""
