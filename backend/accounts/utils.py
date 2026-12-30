import re


def normalize_phone(value: str) -> str:
    digits = re.sub(r"\D", "", value or "")
    if digits.startswith("8") and len(digits) == 11:
        digits = "7" + digits[1:]
    if len(digits) == 10:
        digits = "7" + digits
    if not (digits.startswith("7") and len(digits) == 11):
        raise ValueError("Укажите корректный номер телефона")
    return f"+{digits}"
