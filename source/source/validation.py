"""Input checks shared by every service method (robustness: never trust the caller)."""


class ShopError(Exception):
    """A mistake the user can fix; its message is shown on screen."""


MAX_NUMBER = 10_000_000
MAX_TEXT = 80


def whole_number(value, field, minimum=1):
    """Return value as an int in [minimum, MAX_NUMBER] or raise ShopError."""
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError):
        raise ShopError(f"{field} must be a whole number")
    if not minimum <= number <= MAX_NUMBER:
        raise ShopError(f"{field} must be between {minimum:,} and {MAX_NUMBER:,}")
    return number


def positive(value, field):
    return whole_number(value, field, minimum=1)


def required(value, field):
    text = (value or "").strip()
    if not text:
        raise ShopError(f"{field} is required")
    if len(text) > MAX_TEXT:
        raise ShopError(f"{field} must be at most {MAX_TEXT} characters")
    return text


def password_ok(value):
    if not isinstance(value, str) or len(value) < 8:
        raise ShopError("Password must be at least 8 characters")
    return value
