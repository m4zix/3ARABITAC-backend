def validate_egypt_phone(value: str):
    if not value.isdigit():
        raise ValueError("Phone number must contain digits only")

    if not value.startswith("20"):
        raise ValueError("Phone number must start with '20'")

    if len(value) != 12:
        raise ValueError("Phone number must be exactly 12 digits long")

    return value
