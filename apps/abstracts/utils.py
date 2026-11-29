from django.utils.text import slugify


def generate_unique_slug(text: str, used_slugs: list[str]) -> str:
    """Returns a unique slug from plain text and list of used slugs"""

    base_slug = slugify(text)
    slug = base_slug

    if slug in used_slugs:
        slug_count: int = 1
        while slug in used_slugs:
            slug_count += 1
            slug = slugify(f"{base_slug}-{slug_count}")

    return slug