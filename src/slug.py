"""Turn titles into URL slugs: short, lowercase, safe in a path."""

import re


def slugify(title: str, max_len: int = 60) -> str:
    """Lowercase, keep letters and digits, join words with single dashes."""
    words = re.findall(r"[a-z0-9]+", title.lower())
    slug = "-".join(words)
    # Bug (issue #1): cutting at max_len can leave a trailing dash.
    return slug[:max_len]
