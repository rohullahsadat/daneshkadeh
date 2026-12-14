import phonenumbers
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
def normalize_email(value):
    if not value:
        return None
    value = value.strip().lower()
    validate_email(value)
    return value
def normalize_phone_number(value):
    if not value:
        return None
    value = value.strip()
    if not value.startswith("+"):
        raise ValidationError(
            "Phone number must use international format, e.g. +937XXXXXXXX."
        )
    try:
        parsed = phonenumbers.parse(value, None)
    except phonenumbers.NumberParseException:
        raise ValidationError("Invalid phone number.")
    if not phonenumbers.is_valid_number(parsed):
        raise ValidationError("Invalid phone number.")
    return phonenumbers.format_number(
        parsed,
        phonenumbers.PhoneNumberFormat.E164,
    )
def validate_phone_number(value):
    normalize_phone_number(value)
