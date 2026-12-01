import re


def get_user_permissions(username: str):
    """Resolve a demo project identity into server-side RBAC context.

    Supported IDs:
      AD_<anything>  -> Admin
      HOD_<dept id>  -> HOD scoped to that department
      ST_<dept id>   -> Staff read-only, optionally scoped to that department

    This project does not include a users/password table, so this is role resolution,
    not production authentication. Add real authentication before deployment.
    """
    value = (username or "").strip().upper()
    if value.startswith("AD_"):
        return {"role": "Admin", "can_write": True, "can_delete": True,
                "department_id": None, "table_prefix": ""}
    match = re.fullmatch(r"HOD_(\d+)", value)
    if match:
        return {"role": "HOD", "can_write": False, "can_delete": False,
                "department_id": int(match.group(1)), "table_prefix": ""}
    match = re.fullmatch(r"ST_(\d+)", value)
    if match:
        return {"role": "Staff", "can_write": False, "can_delete": False,
                "department_id": int(match.group(1)), "table_prefix": ""}
    return {"role": "Guest", "can_write": False, "can_delete": False,
            "department_id": None, "table_prefix": ""}
