#!/usr/bin/env python3
import hashlib
import json
import os
import sys

GENESIS = "0" * 64


def compute_digest(prev: str, ts: str, event: str, payload: str) -> str:
    h = hashlib.sha256()
    for part in (prev, ts, event, payload):
        h.update(part.encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()


def set_output(key: str, value: str) -> None:
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as fh:
            fh.write(f"{key}={value}\n")


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: verify_action.py <ledger_or_bundle_path> [fail_on_open_gate]")
        return 1

    target = sys.argv[1]
    fail_on_open = len(sys.argv) > 2 and sys.argv[2].strip().lower() == "true"

    if not os.path.isfile(target):
        print(f"FAIL: target file not found: {target}")
        set_output("verified", "false")
        return 1

    with open(target, "r", encoding="utf-8") as fh:
        raw = fh.read().strip()

    if not raw:
        print("FAIL: ledger file is empty")
        set_output("verified", "false")
        return 1

    gate_open = False
    if raw.startswith("{") and raw.endswith("}") and "\n" not in raw.strip():
        rows = [json.loads(raw)]
    elif raw.startswith("{") and '"ledger"' in raw:
        bundle = json.loads(raw)
        rows = bundle.get("ledger", [])
        gate_open = bool((bundle.get("gate") or {}).get("open", False))
    else:
        rows = [json.loads(line) for line in raw.splitlines() if line.strip()]

    if fail_on_open and gate_open:
        print("FAIL: execution bundle reports gate.open=true while fail_on_open_gate=true")
        set_output("verified", "false")
        return 2

    prev = GENESIS
    for idx, row in enumerate(rows, start=1):
        for field in ("id", "ts", "event", "payload", "prev", "hash"):
            if field not in row:
                print(f"FAIL: entry #{idx} missing required field '{field}'")
                set_output("verified", "false")
                return 2
        if row["id"] != idx or row["prev"] != prev:
            print(f"FAIL: chain linkage broken at entry #{idx}")
            set_output("verified", "false")
            return 2
        expected = compute_digest(row["prev"], row["ts"], row["event"], row["payload"])
        if row["hash"] != expected:
            print(f"FAIL: SHA-256 mismatch at entry #{idx}")
            set_output("verified", "false")
            return 2
        prev = row["hash"]

    set_output("verified", "true")
    set_output("entries", str(len(rows)))
    set_output("head_hash", prev)
    print(f"PASS: verified {len(rows)} entries | head={prev[:16]}... | gate_open={gate_open}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
