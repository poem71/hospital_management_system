def validate_national_id(nid: str) -> bool:
    return nid.isdigit() and len(nid) == 10