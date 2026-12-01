"""Tests for the ports and services check.

These tests feed the check fake ss output, so they never open a real
port. The sample lines match what ss printed on my clean WSL machine.
"""

from checks.ports import check_ports, parse_ss_output

CLEAN_OUTPUT = """\
LISTEN 0 1000 10.255.255.254:53 0.0.0.0:*
LISTEN 0 4096 127.0.0.53%lo:53 0.0.0.0:*
LISTEN 0 4096 127.0.0.54:53 0.0.0.0:*
"""

SEEDED_LINE = 'LISTEN 0 5 0.0.0.0:8888 0.0.0.0:* users:(("python3",pid=2285,fd=3))\n'


def test_parse_reads_port_and_address():
    listeners = parse_ss_output(CLEAN_OUTPUT)
    assert [item["port"] for item in listeners] == [53, 53, 53]
    assert listeners[1]["address"] == "127.0.0.53%lo"


def test_parse_handles_ipv6_address():
    listeners = parse_ss_output("LISTEN 0 128 [::]:22 [::]:*\n")
    assert listeners[0]["port"] == 22
    assert listeners[0]["address"] == "[::]"


def test_clean_system_passes():
    result = check_ports(parse_ss_output(CLEAN_OUTPUT), {53})
    assert result["status"] == "PASS"
    assert result["evidence"] == []


def test_unapproved_port_fails_with_evidence():
    result = check_ports(parse_ss_output(CLEAN_OUTPUT + SEEDED_LINE), {53})
    assert result["status"] == "FAIL"
    assert len(result["evidence"]) == 1
    assert result["evidence"][0]["port"] == 8888
    assert "python3" in result["evidence"][0]["process"]


def test_empty_output_passes():
    result = check_ports(parse_ss_output(""), {53})
    assert result["status"] == "PASS"
