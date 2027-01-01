from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

MAX_IMAGE_BYTES = 5 * 1024 * 1024

# Only http and https, so a saved link can never be a javascript: URL.
validate_web_link = URLValidator(schemes=["http", "https"])


def validate_image_size(image):
    if image.size > MAX_IMAGE_BYTES:
        raise ValidationError("The image must be 5 MB or smaller.")
