def tidy_typed(text: str) -> str:
    """Safe to store, log and show. Postgres can't store some characters."""
    return "".join(letter for letter in text if letter.isprintable()).strip()
