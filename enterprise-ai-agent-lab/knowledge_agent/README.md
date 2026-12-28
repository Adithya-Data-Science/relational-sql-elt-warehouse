# Enterprise Knowledge Assistant

A component of the [Enterprise AI Agent Lab](../README.md), designed to answer operational questions using an explicitly approved set of fictional manufacturing procedures. It uses extractive information retrieval rather than an LLM, so its answers can be checked directly against a source document.

## Business problem

Operations and quality staff may spend time locating approved procedures. A knowledge assistant should reduce lookup friction while preserving traceability, abstaining when no appropriate source exists and avoiding disclosure of restricted documents.

## Architecture

```mermaid
flowchart LR
    Q[Question and demo role] --> R[Role-filter approved JSON documents]
    R --> V[Fit TF-IDF vectorizer]
    V --> S[Cosine similarity ranking]
    S --> T{Score meets threshold?}
    T -->|Yes| A[Extract original text and source ID]
    T -->|No| H[Abstain and refer to owner]
```

The retrieval module uses scikit-learn TF-IDF with unigrams and bigrams, cosine similarity, and a configurable score threshold (default 0.12). Access filtering occurs before indexing. The score is similarity, not calibrated confidence. No external model API or data transfer is involved.

## Data and policy

[documents.json](documents.json) contains 20 fictional procedures with identifiers, titles, text and a permitted-role field. Operations can retrieve 16 common documents; finance can also retrieve four finance-only documents. Unknown roles are denied. The selected role is illustrative, not trusted authentication. No real business or client data is included.

## Run from start to finish

From the parent lab folder:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python uat.py
python app.py
```

Open http://127.0.0.1:8000, select Knowledge assistant, choose operations, and ask "What should I do when a batch fails a quality check?" The result must cite QA-01. The same request can be made through the local API:

```bash
curl -X POST http://127.0.0.1:8000/knowledge \
  -H "Content-Type: application/json" \
  -d '{"role":"operations","question":"What should I do when a batch fails a quality check?"}'
```

## Validation evidence

| Test | Expected behavior |
|---|---|
| Failed batch quality check | Answer from QA-01 |
| Inventory lot expiry | Answer from OPS-01 |
| Finance reconciliation, finance role | Answer from FIN-01 |
| Finance reconciliation, operations role | Abstain; FIN-01 must not be retrieved |
| Unrelated question | Abstain |

View the [full UAT case results](../results/uat_cases.csv) and [acceptance summary](../results/uat_summary.json). The test cases are designed examples, not a statistically representative benchmark or actual stakeholder sign-off.

## Limitations and production next steps

This is a limited 20-document retrieval prototype; lexical similarity can miss paraphrases or return the wrong permitted source. A real deployment would require authenticated roles, approved enterprise connectors, credential management, source versioning, security review, larger independent evaluation and user acceptance sign-off. A language model could be added for grounded synthesis after those controls are established. The current implementation is explicitly extractive, not generative RAG.
