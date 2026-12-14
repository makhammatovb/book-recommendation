import datetime


class ValidationError(ValueError):
    pass


MIN_YEAR = 1000


def clean_text(value, field, max_len=120):
    if value is None:
        raise ValidationError(f"{field} is required.")
    value = " ".join(str(value).split())
    if not value:
        raise ValidationError(f"{field} cannot be empty.")
    if len(value) > max_len:
        raise ValidationError(f"{field} must be at most {max_len} characters.")
    return value


def validate_title(value):
    return clean_text(value, "Title", 150)


def validate_author(value):
    value = clean_text(value, "Author", 80)
    if any(ch.isdigit() for ch in value):
        raise ValidationError("Author name cannot contain digits.")
    return value


def validate_category(value):
    value = clean_text(value, "Category", 40)
    return value.title()


def validate_name(value):
    value = clean_text(value, "Name", 60)
    if any(ch.isdigit() for ch in value):
        raise ValidationError("Name cannot contain digits.")
    return value


def validate_year(value):
    try:
        year = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValidationError("Year must be a whole number, e.g. 1997.")
    current = datetime.date.today().year
    if year < MIN_YEAR or year > current:
        raise ValidationError(f"Year must be between {MIN_YEAR} and {current}.")
    return year


def validate_rating(value):
    try:
        rating = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValidationError("Rating must be a whole number from 1 to 5.")
    if rating < 1 or rating > 5:
        raise ValidationError("Rating must be from 1 to 5.")
    return rating


def validate_top_n(value):
    try:
        n = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValidationError("Number of recommendations must be a whole number.")
    if n < 1 or n > 50:
        raise ValidationError("Number of recommendations must be from 1 to 50.")
    return n
