def normalize_name(value):
    if not isinstance(value, str):
        return ''
    return value.lower().strip()
