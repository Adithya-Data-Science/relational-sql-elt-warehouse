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
python -m unittest discover -s tests -v
python uat.py
python app.py
```

Open http://127.0.0.1:8000. Health endpoint: /health. The local HTTP service presents a knowledge assistant, workflow agent and business-value dashboard. The local demo is read-only, does not call external systems, and sends no data to external model APIs.

- [Enterprise knowledge assistant](knowledge_agent/README.md): ML-based TF-IDF retrieval with source IDs, role-filtered document set and abstention. Extractive answers, not a generative LLM.
- [Business workflow automation agent](workflow_agent/README.md): deterministic tool routing over an approved fictional inventory snapshot loaded into query-only SQLite.
- [Adoption and value dashboard](adoption_dashboard/README.md): simulated pilot telemetry and reconciled usage metrics.
- [Deployment and UAT guide](DEPLOYMENT.md): runbook, stakeholder test cases and production gates.

## Results

18/18 scripted UAT scenarios pass; 11 automated tests check access, SQL read-only enforcement, tool output, HTTP deployment, value metrics and the UAT suite. Fictional telemetry represents 12 sessions, 8 active users (of 12 eligible), 83.33% completion, 66.67% adoption, 52 net minutes saved, and 4.08/5 feedback. These are computed from synthetic pilot events; they do not establish actual user adoption or time savings. See results/ for full output.

## Limitations

No LLM fine-tuning, cloud deployment, production identity enforcement, or live enterprise connectors. The role selector is only a demonstration. Real deployment requires authentication, authorization and source-owner approval, actual stakeholder UAT sign-off, audit logging, monitoring and security review.
