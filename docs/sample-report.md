# Compliance evidence report

- Server: ELIKEM
- Run at: 2026-12-02 14:30:03 EST
- Time to run all checks: 0.00 seconds
- Overall result: FAIL

This report comes from a simulated test machine. The requirement areas are inspired by NERC CIP and are not an official mapping.

## Results

| Check | Requirement area | Result |
| --- | --- | --- |
| Ports and services | Ports and services | FAIL |
| User access | Access control | FAIL |

## Evidence for failures

### Ports and services

- port: 8888, address: 0.0.0.0, process: users:(("python3",pid=692,fd=3))

### User access

- account: testadmin, why_admin: member of the sudo group
