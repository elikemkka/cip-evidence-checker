#!/usr/bin/env bash
# Runs each seeded problem several times and records whether the
# matching check caught it. Also runs both checks on a clean system
# to look for false alarms.
#
# Run it from the project folder, only on a test machine you own.
# It opens a test port and creates a test admin account, then
# removes both.

set -u

RUNS=5
PORT=8888
TEST_USER=testadmin

caught_port=0
caught_user=0
false_alarms=0
server_pid=""

# If the script stops early, still remove the test port and account.
cleanup() {
    if [ -n "$server_pid" ]; then
        kill "$server_pid" 2>/dev/null
    fi
    sudo userdel -r "$TEST_USER" 2>/dev/null
}
trap cleanup EXIT

# Ask for the sudo password once, at the start.
sudo -v

for i in $(seq 1 "$RUNS"); do
    echo "Run $i of $RUNS"

    # Clean system: both checks should pass.
    if python3 -m checks.ports | grep -q "PASS" && python3 -m checks.users | grep -q "PASS"; then
        echo "  Clean system: no false alarms"
    else
        echo "  Clean system: FALSE ALARM"
        false_alarms=$((false_alarms + 1))
    fi

    # Seeded problem 1: an unapproved open port.
    python3 -m http.server "$PORT" > /dev/null 2>&1 &
    server_pid=$!
    sleep 1
    if python3 -m checks.ports | grep -q "Unapproved port $PORT"; then
        echo "  Unapproved port: caught"
        caught_port=$((caught_port + 1))
    else
        echo "  Unapproved port: MISSED"
    fi
    kill "$server_pid"
    wait "$server_pid" 2>/dev/null
    server_pid=""

    # Seeded problem 2: an extra admin account.
    sudo useradd -m -G sudo "$TEST_USER"
    if python3 -m checks.users | grep -q "Unapproved admin $TEST_USER"; then
        echo "  Extra admin: caught"
        caught_user=$((caught_user + 1))
    else
        echo "  Extra admin: MISSED"
    fi
    sudo userdel -r "$TEST_USER" 2>/dev/null
done

echo ""
echo "Results from $RUNS runs on $(hostname), $(date '+%Y-%m-%d %H:%M %Z')"
echo "Unapproved port caught: $caught_port of $RUNS"
echo "Extra admin caught: $caught_user of $RUNS"
echo "False alarms on a clean system: $false_alarms of $RUNS"
