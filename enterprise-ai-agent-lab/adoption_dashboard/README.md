# AI Adoption and Business Value Dashboard

A reporting component of the [Enterprise AI Agent Lab](../README.md). It translates fictional pilot telemetry into transparent adoption and efficiency KPIs to demonstrate how an AI enablement team could monitor a pilot.

## Business questions

- How many eligible users have interacted with the assistant?
- How often are pilot tasks successfully completed?
- Is the net time saving positive after accounting for unsuccessful attempts?
- How are usage and satisfaction distributed across departments?

## Input and calculation definitions

[pilot_events.csv](pilot_events.csv) contains 600 fictional session events across eight weeks; [events.csv](events.csv) is a small hand-checkable fixture. The expanded file contains with user identifier, department, task, completion flag, manual baseline duration, assisted duration and feedback score. The eligible cohort is 60 fictional users from [cohort.csv](cohort.csv). The implementation in [metrics.py](metrics.py) validates field ranges and computes:

| Metric | Definition | Synthetic result |
|---|---|---:|
| Sessions | Number of events | 600 |
| Active users | Distinct user IDs | 53 |
| Adoption | Active users / eligible cohort | 88.33% |
| Completion | Successful events / all events | 85.67% |
| Net time saved | Sum(baseline minutes - assisted minutes), all events | 3,107 min |
| Mean feedback | Average rating on five-point scale | 3.74/5 |

No values are actual Corbion outcomes or verified real savings. The baseline is simulated; a real pilot would require comparable, measured pre/post task times.

## Run from start to finish

From the parent lab folder:

```bash
python -m pip install -r requirements.txt
python generate_pilot.py
python adoption_dashboard/metrics.py
python uat.py
python app.py
```

Open http://127.0.0.1:8000 and scroll to Adoption and business value. The dashboard fetches calculated values from the /metrics endpoint, with department and week filters, weekly completion-rate bars and department session bars. Adoption denominators use the eligible cohort (filtered by department when selected), not just observed sessions. The [metrics JSON](../results/adoption_metrics.json) is a reproducible snapshot; [test_lab.py](../tests/test_lab.py) checks counts, rates and time savings against independently calculated expected values.

## Evaluation protocol for a real pilot

Agree the eligible cohort and target tasks before launch. Baseline the same tasks without the assistant. Capture successful and unsuccessful sessions, time, error reports and feedback with consent and minimal identifiers. Review adoption and failure patterns by department; distinguish observed time savings from monetary ROI, which requires validated labor or process costs. A stakeholder must sign off on metric definitions, source completeness and deployment decisions.

## Limitations

This dashboard has small fictional inputs, no live telemetry or persistence, and no real adoption measurement. It demonstrates metric reproducibility and a repeatable reporting process, not business impact at a real organization.
