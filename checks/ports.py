"""Ports and services check.

Lists every TCP port listening on this machine and flags any port
that is not in config/approved.json.
"""

import json
import subprocess
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "approved.json"
REQUIREMENT_AREA = "Ports and services"


def load_approved_ports(config_path=CONFIG_PATH):
    """Read the approved port numbers from the settings file."""
    with open(config_path) as f:
        config = json.load(f)
    return {entry["port"] for entry in config["approved_ports"]}


def get_listening_ports():
    """Run ss and return its raw text output."""
    result = subprocess.run(
        ["ss", "-tlnpH"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def parse_ss_output(text):
    """Turn the text from ss into a list of listeners.

    Each listener records the port number, the address it listens on,
    and the program that owns it. The program only shows up when the
    check runs with sudo.
    """
    listeners = []
    for line in text.strip().splitlines():
        fields = line.split()
        if len(fields) < 4:
            continue
        address, port = fields[3].rsplit(":", 1)
        listeners.append({
            "port": int(port),
            "address": address,
            "process": fields[5] if len(fields) > 5 else "unknown (run with sudo to see)",
        })
    return listeners


def check_ports(listeners, approved_ports):
    """Compare listeners to the approved list and return the result."""
    unapproved = [item for item in listeners if item["port"] not in approved_ports]
    return {
        "check": "Ports and services",
        "requirement_area": REQUIREMENT_AREA,
        "status": "PASS" if not unapproved else "FAIL",
        "evidence": unapproved,
    }


def run():
    """Run the whole check on this machine."""
    approved = load_approved_ports()
    listeners = parse_ss_output(get_listening_ports())
    return check_ports(listeners, approved)


if __name__ == "__main__":
    result = run()
    print(f"{result['check']}: {result['status']}")
    for item in result["evidence"]:
        print(f"  Unapproved port {item['port']} on {item['address']}, program: {item['process']}")
