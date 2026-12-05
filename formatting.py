"""Number formatting helpers for Calsolo.

Group digits into thousands with comma separators: 1000 shows as 1,000 and
1000000 shows as 1,000,000. The input box and the history output both use
these helpers. The calc engine receives plain digits only, so callers must
remove the separators before evaluation.
"""

import re

SEPARATOR = ","


def _group_run(digits: str) -> str:
    """Insert separators into one run of digits. Leading zeros stay."""
    if len(digits) <= 3:
        return digits
    head = len(digits) % 3 or 3
    parts: list[str] = [digits[:head]]
    for index in range(head, len(digits), 3):
        parts.append(digits[index:index + 3])
    return SEPARATOR.join(parts)


def group_thousands(number: str) -> str:
    """Insert separators into the integer part of one numeric string."""
    sign = ""
    if number.startswith("-"):
        sign = "-"
        number = number[1:]
    int_part, dot, frac = number.partition(".")
    return f"{sign}{_group_run(int_part)}{dot}{frac}"


def group_digits_in_text(text: str) -> str:
    """Insert separators into whole-number runs inside free text.

    Digits after a decimal point stay ungrouped, so 2.5 and 0.123456 keep
    their exact value. Example: ``x = 10000 * 2`` becomes ``x = 10,000 * 2``.
    """
    out: list[str] = []
    last = 0
    for match in re.finditer(r"\d+", text):
        start, end = match.span()
        if start > 0 and text[start - 1] == ".":
            continue  # fractional digits: do not group
        out.append(text[last:start])
        out.append(_group_run(match.group()))
        last = end
    out.append(text[last:])
    return "".join(out)


def strip_separators(text: str) -> str:
    """Remove separators from text before the calc engine evaluates it."""
    return text.replace(SEPARATOR, "")


def format_number(value: float) -> str:
    """Format a numeric result with separators and no scientific notation."""
    if isinstance(value, float):
        if value == int(value):
            return group_thousands(str(int(value)))
        decimal = f"{value:.10f}".rstrip("0").rstrip(".")
        return group_thousands(decimal)
    if isinstance(value, int):
        return group_thousands(str(value))
    return str(value)


def cursor_after_digits(text: str, digit_count: int) -> int:
    """Return the caret position that follows the given count of digits."""
    if digit_count <= 0:
        return 0
    seen = 0
    for index, char in enumerate(text):
        if char.isdigit():
            seen += 1
            if seen == digit_count:
                return index + 1
    return len(text)
