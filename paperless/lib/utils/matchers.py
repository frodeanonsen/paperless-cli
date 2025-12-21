import re
from collections.abc import Callable


def build_matcher(needle: str, use_regex: bool = False, case_sensitive: bool = False) -> Callable[[str], bool]:
    """
    Build a text matching function based on the given parameters.

    Args:
        needle: Text or regex pattern to search for
        use_regex: Whether to treat needle as a regular expression
        case_sensitive: Whether to use case-sensitive matching

    Returns:
        A function that takes a text string and returns True if it matches
    """
    if use_regex:
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(needle, flags=flags)
        return lambda text: bool(pattern.search(text or ""))
    else:
        if case_sensitive:
            return lambda text: needle in (text or "")
        low = needle.lower()
        return lambda text: low in (text or "").lower()
