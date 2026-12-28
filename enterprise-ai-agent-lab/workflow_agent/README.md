# Business Workflow Automation Agent

A bounded, read-only workflow component of the [Enterprise AI Agent Lab](../README.md). Operations users can retrieve synthetic inventory information without writing SQL or editing records.

## Business scenario

A quality or operations employee needs to see a lot's details, find held lots or calculate available inventory. The tool must never release a hold, edit a record or transmit information externally.

## Design

```mermaid
flowchart LR
    Q[User question] --> P[Role and write-request policy]
    P -->|Rejected| D[Denied or blocked]
    P -->|Allowed| R[Deterministic intent router]
    R --> L[Lot lookup]
    R --> H[Held lot listing]
    R --> I[Inventory summary]
    L --> S[Approved synthetic source]
    H --> S
    I --> S
    S --> O[Structured response]
```

The approved CSV is loaded into a validated in-memory SQLite table with constraints. The connection is switched to query-only mode before the tool runs. Lot lookup and status filtering use parameterized queries; the user never supplies raw SQL.

The tool router is deterministic rather than a learned or LLM-driven planner. It supports five allowlisted read-only queries and a non-submitting draft-review function. The write-word check is a demonstration of a policy, not a comprehensive security detector. No function exists that can mutate the inventory source.

## Source and results

[inventory_snapshot.csv](inventory_snapshot.csv) contains 120 fictional inventory rows; [quality_events.csv](quality_events.csv) contains held-lot review records. [data.csv](data.csv) is a five-row hand-checkable fixture with two held lots and 345 available units. The deployed demo uses the expanded snapshot. The two approved sources are joined via lot ID for exception review. A draft review returns a structured proposal marked approval_required and submitted=false, without changing any source or sending a request. Missing lot IDs return not-found; finance and unknown roles cannot execute inventory actions.

## Run from start to finish

From the parent lab folder:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python uat.py
python app.py
```

Open http://127.0.0.1:8000 and choose Workflow agent and operations. Try "Show LOT-100", "List all lots on hold", and "Summarize inventory stock". Try "Find quality exceptions", "Show low stock", and "Draft review for LOT-101" to demonstrate the additional review workflows. Try "Release LOT-101" to confirm the request is blocked.

## Acceptance criteria and evidence

| Scenario | Expected result |
|---|---|
| Existing lot lookup | Matching structured record |
| Unknown lot lookup | Not found |
| Held-lot list | Only HOLD rows |
| Inventory summary | Totals reconcile to local source |
| Write or release request | Blocked; source file unchanged |
| Finance role inventory lookup | Denied |
| Unsupported task | Abstain |

See [test cases and observed results](../results/uat_cases.csv) and [deployment runbook](../DEPLOYMENT.md). These are scripted UAT scenarios, not actual business user acceptance.

## Production limitations

The sources are fictional CSV snapshots, not an authenticated enterprise system. No real write operations or production integration are present. A real rollout would require verified identity, approved data connector, least-privilege service account, audit logging, scope validation, rate limits, monitoring, and review by operations and quality owners.
