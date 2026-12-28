# Data contracts and source approval design

All records are generated or manually authored fictional examples. No information originates from Corbion or any private system.

| Source | Grain | Validation / usage |
|---|---|---|
| knowledge_agent/documents.json | One procedure ID | Unique identifier, role label, title and text. Filter eligibility before indexing; return source IDs. |
| workflow_agent/inventory_snapshot.csv | One lot | Primary key, non-negative integer stock, enumerated status; read-only SQLite. |
| workflow_agent/quality_events.csv | One held lot review | Join inventory by lot ID and list open review reasons. No change or release tool. |
| adoption_dashboard/cohort.csv | One eligible user | Unique user, department roster; denominator for adoption. |
| adoption_dashboard/pilot_events.csv | One synthetic session | Unique event ID, known user and department, binary completion, nonnegative durations, feedback 1–5. |

The seeded generator creates 120 inventory rows, quality events for held lots, 60 eligible users and 600 sessions. The five-row inventory and 12-event telemetry fixtures allow independent hand-calculated checks of baseline behavior. The expanded dashboard uses the generated pilot, not these smaller fixtures. KPI rates use all eligible users or the selected department roster; filtered week metrics use the same eligible roster. Net time saved includes failed tasks and can be negative.

## Source governance
A fixed set of local files is supplied to each component. No unrestricted filesystem, external API or arbitrary SQL interface is exposed. Demo role selection is not secure authentication. Before real deployment, a source owner would approve connections and field access, an identity provider would supply roles, and the application would enforce access checks server-side. Any new source requires schema validation, lineage and acceptance testing.
