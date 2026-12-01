"""Tests for the user access check.

These tests feed the check fake admin lists, so they never create a
real account.
"""

import json

from checks.users import check_admins, load_approved_admins

APPROVED = {"root", "eliadotey"}

CLEAN_ADMINS = {
    "root": "user ID 0 (full superuser)",
    "eliadotey": "member of the sudo group",
}


def test_clean_system_passes():
    result = check_admins(CLEAN_ADMINS, APPROVED)
    assert result["status"] == "PASS"
    assert result["evidence"] == []


def test_extra_sudo_member_fails_with_evidence():
    admins = dict(CLEAN_ADMINS, testadmin="member of the sudo group")
    result = check_admins(admins, APPROVED)
    assert result["status"] == "FAIL"
    assert result["evidence"] == [
        {"account": "testadmin", "why_admin": "member of the sudo group"}
    ]


def test_hidden_second_root_fails():
    admins = dict(CLEAN_ADMINS, backdoor="user ID 0 (full superuser)")
    result = check_admins(admins, APPROVED)
    assert result["status"] == "FAIL"
    assert result["evidence"][0]["account"] == "backdoor"


def test_load_approved_admins_reads_settings_file(tmp_path):
    settings = {
        "approved_ports": [],
        "approved_admins": [
            {"account": "root", "reason": "test"},
            {"account": "eliadotey", "reason": "test"},
        ],
        "monitored_files": [],
    }
    config_file = tmp_path / "approved.json"
    config_file.write_text(json.dumps(settings))
    assert load_approved_admins(config_file) == {"root", "eliadotey"}
