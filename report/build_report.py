"""Evidence report builder.

Runs every check and writes a one-page Markdown report with the date,
time, server name, the result of each check, and the evidence for
every failure.
"""

import socket
import time
from datetime import datetime
from pathlib import Path

from checks import ports, users

CHECKS = [ports, users]
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


def run_all_checks():
    """Run each check and collect the results.

    If a check crashes, it is recorded as ERROR instead of stopping
    the whole report.
    """
    results = []
    for check in CHECKS:
        try:
            results.append(check.run())
        except Exception as error:
            results.append({
                "check": check.__name__.split(".")[-1],
                "requirement_area": getattr(check, "REQUIREMENT_AREA", "unknown"),
                "status": "ERROR",
                "evidence": [{"error": str(error)}],
            })
    return results


def format_evidence(item):
    """Turn one piece of evidence into a readable line."""
    return ", ".join(f"{key}: {value}" for key, value in item.items())


def build_report(results, server_name, run_time, duration_seconds):
    """Build the report text from the check results."""
    overall = "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL"
    lines = [
        "# Compliance evidence report",
        "",
        f"- Server: {server_name}",
        f"- Run at: {run_time.strftime('%Y-%m-%d %H:%M:%S %Z')}",
        f"- Time to run all checks: {duration_seconds:.2f} seconds",
        f"- Overall result: {overall}",
        "",
        "This report comes from a simulated test machine. The requirement areas "
        "are inspired by NERC CIP and are not an official mapping.",
        "",
        "## Results",
        "",
        "| Check | Requirement area | Result |",
        "| --- | --- | --- |",
    ]
    for r in results:
        lines.append(f"| {r['check']} | {r['requirement_area']} | {r['status']} |")

    lines += ["", "## Evidence for failures", ""]
    failures = [r for r in results if r["status"] != "PASS"]
    if not failures:
        lines.append("No failures. Every check passed.")
    for r in failures:
        lines += [f"### {r['check']}", ""]
        for item in r["evidence"]:
            lines.append(f"- {format_evidence(item)}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main():
    """Run the checks, build the report, print it and save it."""
    start = time.perf_counter()
    run_time = datetime.now().astimezone()
    results = run_all_checks()
    duration = time.perf_counter() - start

    report = build_report(results, socket.gethostname(), run_time, duration)
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"report-{run_time.strftime('%Y%m%d-%H%M%S')}.md"
    path.write_text(report)
    print(report)
    print(f"Saved to {path}")


if __name__ == "__main__":
    main()
