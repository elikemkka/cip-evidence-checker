# CIP evidence checker

A Python and Bash tool that checks a Linux server against security rules inspired by NERC CIP, the security standards for the North American power grid, and writes an audit-ready evidence report. This is a learning project that runs only on a test machine I own. It is not a compliance product and has not been reviewed or approved by NERC or anyone else.

## Results

All results come from one simulated machine (Ubuntu on WSL) on December 2, 2026.

| Measure | Result |
| --- | --- |
| Unapproved open port caught | 5 of 5 runs |
| Extra admin account caught | 5 of 5 runs |
| False alarms on a clean system | 0 of 5 runs |
| Automated tests passing | 9 of 9 |
| Time for one full run | 0.03 seconds |

## What it checks

| Check | What it looks at | Related NERC CIP requirement |
| --- | --- | --- |
| Ports and services | Every listening TCP port, compared to an approved list | CIP-007 R1 Part 1.1: disable or prevent unneeded network accessibility |
| User access | Every account with admin rights (user ID 0 or a member of the sudo group), compared to an approved list | CIP-004 R4 Part 4.3: verify user accounts, groups and their privileges are correct and necessary |

The approved ports and admin accounts live in `config/approved.json`, each with a reason. The checks compare the machine against that file and report PASS or FAIL with evidence for every failure.

The requirement links are my own reading of [CIP-007-7](https://www.nerc.com/pa/Stand/Reliability%20Standards/CIP-007-7.pdf) and [CIP-004-7](https://www.nerc.com/pa/Stand/Reliability%20Standards/CIP-004-7.pdf) on nerc.com. They show which requirement each check is inspired by. They are not an official compliance mapping.

## How to run it

On Ubuntu or WSL:

```
git clone https://github.com/elikemkka/cip-evidence-checker.git
cd cip-evidence-checker
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 -m report.build_report
```

The report prints on screen and is saved in the `output` folder.

To run the tests:

```
python3 -m pytest -v
```

To repeat the seeded problem runs (only on a machine you own, because it opens a test port and creates a test admin account, then removes both):

```
bash scripts/seeded_runs.sh
```

## Sample report

Each report has the server name, date and time, run time, an overall result, a PASS or FAIL line for each check, and the evidence for every failure. If a check crashes, it shows as ERROR, never PASS.

See [docs/sample-report.md](docs/sample-report.md) for a report with both seeded problems caught: port 8888 open on every address, and an extra admin account named testadmin.

## How it was tested

- **Manual runs.** Each check passed on a clean system, failed with correct evidence when its problem was planted, and passed again once the problem was removed.
- **Automated tests.** 9 pytest tests feed the checks fake data, so they never touch the real system. One test proves the user access check catches a hidden second root account (user ID 0) without creating one.
- **Repeated seeded runs.** `scripts/seeded_runs.sh` runs each seeded problem 5 times and counts catches and false alarms. Output: [docs/seeded-results.txt](docs/seeded-results.txt).

## Project layout

| Path | Contents |
| --- | --- |
| `checks/` | The ports and user access checks |
| `config/approved.json` | Approved ports and admin accounts, each with a reason |
| `report/build_report.py` | Runs every check and writes the report |
| `tests/` | Automated tests |
| `scripts/seeded_runs.sh` | Repeats the seeded problems and counts the results |
| `docs/` | Sample report and seeded run results |

## Limits

- Runs on one simulated machine, not a real power grid system or network.
- Checks TCP ports only, not UDP.
- Compares port numbers only. It does not check which address a port listens on.
- Does not yet check for file changes or security logging.
- A real audit tool would also need official requirement IDs, proof the report was not edited, reviewer sign-off and record retention.

## Next steps

1. Configuration baseline check: hash key system files and flag any change
2. AWS version: check an AWS account I own
3. Event logging check: confirm security events are logged and kept
4. GitHub Actions: run the tests on every push

