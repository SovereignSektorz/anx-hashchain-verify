# ArcaneXus SHA-256 Hash-Chain Verifier

A zero-dependency Python GitHub Action that validates append-only SHA-256 hash-chained JSONL audit logs and execution evidence bundles inside CI/CD pipelines.

## Usage

```yaml
steps:
  - uses: actions/checkout@v4
  - name: Verify Execution Ledger
    uses: SovereignSektorz/anx-hashchain-verify@v1.0.0
    with:
      ledger_path: ./truth/satellite-ledger.jsonl
      fail_on_open_gate: 'true'
```

## Why Use This
- **Zero External Dependencies:** Runs on pure Python 3 standard library (`hashlib`, `json`).
- **Tamper Detection:** Detects edited fields, deleted entries, or reordered records across any append-only JSONL ledger.
- **Enterprise Customizations:** Need custom compliance reporting, air-gapped CI runners, or tamper-evident audit pipelines? Contact **Michael Joseph Sandford, Principal Systems Architect, ArcaneXus OS**.
