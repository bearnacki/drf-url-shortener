import secrets
import string
from django.db import IntegrityError, transaction

from .models import ShortURL

AVAILABLE_CHARS = string.ascii_letters + string.digits
DEFAULT_CODE_LENGTH = 6
MAX_GENERATION_ATTEMPTS = 5


def generate_short_code(length: int = DEFAULT_CODE_LENGTH) -> str:
    return "".join(secrets.choice(AVAILABLE_CHARS) for _ in range(length))


def create_or_get_short_code(original_url: str) -> tuple[ShortURL, bool]:
    existing = ShortURL.objects.filter(original_url=original_url).first()
    if existing:
        return existing, False

    for _ in range(MAX_GENERATION_ATTEMPTS):
        code = generate_short_code()
        try:
            with transaction.atomic():
                obj = ShortURL.objects.create(
                    original_url=original_url,
                    code=code,
                )
            return obj, True
        except IntegrityError:
            existing = ShortURL.objects.filter(original_url=original_url).first()
            if existing:
                return existing, False

    raise RuntimeError("Failed to generate a unique short code.")
