# Enterprise AI Agent Lab

One integrated AI-assisted portfolio prototype for enterprise AI enablement, using fictional ingredients-manufacturing workflows and approved synthetic data. No proprietary Corbion data or actual employee usage is included.

The three folders below are components of this one application, not independent projects.

## Stakeholder requirements and design

| Need | Acceptance criterion | Component |
|---|---|---|
| Quality/operations need grounded policy answers | Answer cites an approved source or abstains | Knowledge agent |
| Operations need quick stock and hold checks | Only allowlisted read-only tools; never modify production records | Workflow agent |
| Finance needs restricted documents | Retrieval uses role-filtered sources | Knowledge agent |
| Business owner needs repeatable testing | Document expected results and run UAT cases | UAT suite |
| Product owner needs adoption/value evidence | Report active users, completion, baseline vs actual time | Adoption dashboard |

These are hypothetical stakeholder requirements, not interviews with real Corbion staff.

## Run and deploy locally

Python 3.10+ with pip. From this folder:

```bash
python -m pip install -r requirements.txt
python generate_pilot.py
python -m unittest discover -s tests -v
python uat.py
python app.py
```

Open http://127.0.0.1:8000. Health endpoint: /health. The local HTTP service presents a knowledge assistant over 20 approved synthetic procedures, a read-only workflow agent over 120 inventory rows and a separate quality review table, and an interactive business-value dashboard with week and department filters. Each named component links to its own implementation, data and documentation; all run within the shared app. The local demo is read-only, does not call external systems, and sends no data to external model APIs.

- [Enterprise knowledge assistant](knowledge_agent/README.md): ML-based TF-IDF retrieval with source IDs, role-filtered document set and abstention. Extractive answers, not a generative LLM.
- [Business workflow automation agent](workflow_agent/README.md): deterministic tool routing over an approved fictional inventory snapshot loaded into query-only SQLite.
- [Adoption and value dashboard](adoption_dashboard/README.md): simulated pilot telemetry and reconciled usage metrics.
- [Deployment and UAT guide](DEPLOYMENT.md): runbook, stakeholder test cases and production gates.

## Results

25/25 scripted UAT scenarios pass; 14 automated tests check access, SQL read-only enforcement, tool output, HTTP deployment, value metrics and the UAT suite. Fictional telemetry represents 600 sessions across eight weeks, 53 active users (of 60 eligible), 85.67% completion, 88.33% adoption, 3,107 net minutes saved, and 3.74/5 feedback. These are computed from synthetic pilot events; they do not establish actual user adoption or time savings. See [UAT evidence](results/uat_cases.csv), [automated test output](results/test_run.txt), and [calculated pilot metrics](results/adoption_metrics.json). The data generator uses a fixed seed; all expanded CSV inputs are also committed. See [data dictionary and reconciliation rules](DATA_DICTIONARY.md).

## Limitations

No LLM fine-tuning, cloud deployment, production identity enforcement, or live enterprise connectors. The role selector is only a demonstration. Real deployment requires authentication, authorization and source-owner approval, actual stakeholder UAT sign-off, audit logging, monitoring and security review.
