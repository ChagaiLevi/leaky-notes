#!/usr/bin/env python3
"""Re-run the W9D2 session audit commands against leaky-notes.

Each row of session-audit.md (1A, 2B, ...) gets its own evidence file in
sa/evidence/, holding every command exactly as it was run, followed by its output.

Run it from the sa/ folder, with the server already running (npm run dev):
    python3 run_session_audit.py              # all checks, no revocation
    python3 run_session_audit.py --revoke     # also step 4B: revoke the am/ jars
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

B = "http://127.0.0.1:3001"
DB = "../backend/data/leaky-notes.db"
OUT = Path("evidence")
LOGIN_ALICE = '-X POST -H "username: alice" -H "password: dummy-alice-password"'
LOGIN_BOB = '-X POST -H "username: bob" -H "password: dummy-bob-password"'


def run(cmd):
    """Run one shell command and return it together with its output."""
    result = subprocess.run(
        ["bash", "-c", cmd],
        env={**os.environ, "B": B},
        capture_output=True,
        text=True,
        timeout=20,
    )
    output = (result.stdout + result.stderr).replace("\r", "").rstrip("\n")
    return f"$ {cmd}\n{output}\n\n" if output else f"$ {cmd}\n\n"


def step(filename, row, title, commands):
    """Run the commands of one table row and save them to evidence/<filename>."""
    text = f"# {row} · {title}\n# B={B}\n\n"
    for cmd in commands:
        text += run(cmd)
    (OUT / filename).write_text(text)
    print(f"wrote {OUT / filename}")


def preflight():
    """Stop early if we are in the wrong folder or a tool / the server is missing."""
    if not Path("../backend/data").is_dir() or not Path("../am").is_dir():
        sys.exit("Run this from the sa/ folder (next to backend/ and am/).")
    for tool in ("curl", "sqlite3", "npm"):
        if shutil.which(tool) is None:
            sys.exit(f"Missing tool: {tool}")
    code = subprocess.run(
        ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", f"{B}/api/me/"],
        capture_output=True, text=True,
    ).stdout
    if code == "000":
        sys.exit("Server is not answering. Start it first: cd ../backend && npm run dev")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--revoke", action="store_true",
                        help="also log out the old tokens in am/alice.jar and am/bob.jar")
    args = parser.parse_args()

    os.chdir(Path(__file__).resolve().parent)
    preflight()
    OUT.mkdir(exist_ok=True)

    step("0-seed.txt", "0", "Starting state: seed before step 1", [
        "(cd ../backend && npm run seed)",
    ])

    step("1C-set-cookie.txt", "1C", "Two logins as alice: Set-Cookie and jar field 5", [
        f'curl -s -i {LOGIN_ALICE} -c a1.jar "$B/api/login"',
        f'curl -s -i {LOGIN_ALICE} -c a2.jar "$B/api/login"',
        "tail -n 1 a1.jar | cut -f5",
    ])

    step("1A-token-length.txt", "1A", "Token length", [
        "tail -n 1 a1.jar | cut -f7 | tr -d '\\n' | wc -c",
        "tail -n 1 a2.jar | cut -f7 | tr -d '\\n' | wc -c",
    ])

    step("1B-two-tokens.txt", "1B", "Two logins: are the values related?", [
        "tail -n 1 a1.jar | cut -f7",
        "tail -n 1 a2.jar | cut -f7",
    ])

    step("2A-made-up-token.txt", "2A", "Made-up token on /api/me/", [
        'curl -s -i -b "session=attacker123" "$B/api/me/"',
    ])

    step("2B-login-with-made-up-token.txt", "2B", "Login while sending a made-up token", [
        f'curl -s -i {LOGIN_ALICE} -b "session=attacker123" "$B/api/login"',
    ])

    step("2C-login-over-session.txt", "2C", "Previous session after a new login", [
        f'curl -s {LOGIN_BOB} -b a1.jar -c a1-then-bob.jar -o /dev/null "$B/api/login"',
        'curl -s -b a1.jar "$B/api/me/"',
        'curl -s -b a1-then-bob.jar "$B/api/me/"',
    ])

    step("3A-schema.txt", "3A", "Sessions table columns", [
        f'sqlite3 {DB} ".schema sessions"',
    ])

    step("3B-stored-as-is.txt", "3B", "Token stored as-is or hashed", [
        f'sqlite3 {DB} "SELECT user_id, substr(session_id, 1, 12) FROM sessions;"',
        "tail -n 1 a1.jar | cut -f7 | cut -c1-12",
    ])

    step("3C-row-count.txt", "3C", "Number of rows in sessions", [
        f'sqlite3 {DB} "SELECT COUNT(*) FROM sessions;"',
    ])

    step("4A-repo-tokens.txt", "4A", "Tokens from the public repo (late November)", [
        "tail -n 1 ../am/alice.jar | cut -f5",
        'curl -s -i -b ../am/alice.jar "$B/api/me/"',
        "tail -n 1 ../am/bob.jar | cut -f5",
        'curl -s -i -b ../am/bob.jar "$B/api/me/"',
    ])

    if args.revoke:
        step("4B-revoke-repo-tokens.txt", "4B", "Revoke the repo tokens and check that they are dead", [
            'curl -s -i -b ../am/alice.jar "$B/api/logout"',
            'curl -s -i -b ../am/alice.jar "$B/api/me/"',
            'curl -s -i -b ../am/bob.jar "$B/api/logout"',
            'curl -s -i -b ../am/bob.jar "$B/api/me/"',
        ])

    step("5A-session-after-seed.txt", "5A", "Session after npm run seed", [
        f'curl -s {LOGIN_ALICE} -c fresh.jar "$B/api/login"',
        'curl -s -i -b fresh.jar "$B/api/me/"',
        "(cd ../backend && npm run seed)",
        'curl -s -i -b fresh.jar "$B/api/me/"',
    ])

    try:
        step("5B-orphan-me.txt", "5B", "Orphan session (user 99 does not exist) on /api/me/", [
            f"sqlite3 {DB} \"INSERT INTO sessions (session_id, user_id) VALUES ('orphan-test', 99);\"",
            'curl -s -i --max-time 5 -b "session=orphan-test" "$B/api/me/"',
        ])
        step("5C-orphan-users-99.txt", "5C", "Orphan session on /api/users/99", [
            'curl -s -i --max-time 5 -b "session=orphan-test" -w "\\ncode: %{http_code}\\n" "$B/api/users/99"; '
            'echo "curl exit code: $?"',
        ])
    finally:
        step("cleanup.txt", "Cleanup", "Remove the orphan test row", [
            f"sqlite3 {DB} \"DELETE FROM sessions WHERE session_id = 'orphan-test';\"",
        ])

if __name__ == "__main__":
    main()