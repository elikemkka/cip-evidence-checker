"""User access check.

Finds every account with admin rights on this machine and flags any
account that is not in config/approved.json.
"""

import grp
import json
import pwd
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "approved.json"
REQUIREMENT_AREA = "Access control"
ADMIN_GROUPS = ["sudo", "admin"]


def load_approved_admins(config_path=CONFIG_PATH):
    """Read the approved admin account names from the settings file."""
    with open(config_path) as f:
        config = json.load(f)
    return {entry["account"] for entry in config["approved_admins"]}


def get_admin_accounts():
    """Find every account with admin rights, and why it has them.

    An account is an admin if its user ID is 0 (like root), or if it
    belongs to an admin group such as sudo.
    """
    admins = {}
    for user in pwd.getpwall():
        if user.pw_uid == 0:
            admins[user.pw_name] = "user ID 0 (full superuser)"
    for group_name in ADMIN_GROUPS:
        try:
            group = grp.getgrnam(group_name)
        except KeyError:
            continue
        for member in group.gr_mem:
            admins.setdefault(member, f"member of the {group_name} group")
    return admins


def check_admins(admins, approved_admins):
    """Compare admin accounts to the approved list and return the result."""
    unapproved = [
        {"account": name, "why_admin": why}
        for name, why in sorted(admins.items())
        if name not in approved_admins
    ]
    return {
        "check": "User access",
        "requirement_area": REQUIREMENT_AREA,
        "status": "PASS" if not unapproved else "FAIL",
        "evidence": unapproved,
    }


def run():
    """Run the whole check on this machine."""
    approved = load_approved_admins()
    return check_admins(get_admin_accounts(), approved)


if __name__ == "__main__":
    result = run()
    print(f"{result['check']}: {result['status']}")
    for item in result["evidence"]:
        print(f"  Unapproved admin {item['account']}: {item['why_admin']}")
