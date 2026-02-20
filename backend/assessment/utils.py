def validate_curriculum_tag(tag: str) -> bool:
    """Validate curriculum tag format: BF_[LEVEL]_[SUBJECT]_[TOPIC]

    - Must start with 'BF_'
    - Must contain at least 4 parts separated by '_'

    Returns True if tag is empty/None (no validation needed), or valid.
    Returns False for invalid formats.
    """
    if tag is None:
        return True
    tag = str(tag).strip()
    if tag == '':
        return True
    if not tag.startswith('BF_'):
        return False
    parts = tag.split('_')
    return len(parts) >= 4
