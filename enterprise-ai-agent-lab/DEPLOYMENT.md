# Repeatable deployment & user acceptance guide

1. Record stakeholder use cases and the intended source owner. Confirm source scope, data classification and access rules.
2. Install pinned dependencies in an isolated environment. Run unit tests and UAT; inspect results/uat_cases.csv.
3. Start python app.py on localhost and confirm /health. Verify knowledge retrieval with source citation, a valid lot lookup, refusal of release requests, finance-only denial, and the metrics display.
4. Record real UAT owner, date, observed results, defects and decision in a separate sign-off record. The checked-in scripted test results are not real user sign-off.
5. Before production, replace demo role selection with verified identity and enforce least-privilege source and tool permissions; add authentic enterprise connectors, logging, secret management, monitoring, deployment approvals and rollback plan.
6. Define eligible-user population and baseline timing method before pilot; collect consented anonymized events, report completion, adoption, duration, feedback and failures. Separate projected savings from verified business value.
7. Retest after source or policy changes; stop or roll back on failed access checks or regressions.

Acceptance criteria are in README.md and executable scripted scenarios are in uat.py. Re-run the same suite after any configuration change.
