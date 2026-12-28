"""Local extractive retrieval agent: no cloud model or external data transfer."""
import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
DOCS=Path(__file__).with_name('documents.json')
def answer(question, role='operations', threshold=.12):
    if role not in {'operations','finance'}:return {'status':'denied','answer':'Unknown role.','sources':[]}
    docs=[d for d in json.loads(DOCS.read_text()) if d['role'] in ('all',role)]
    corpus=[d['title']+' '+d['text'] for d in docs]
    vectorizer=TfidfVectorizer(stop_words='english',ngram_range=(1,2))
    matrix=vectorizer.fit_transform(corpus)
    scores=cosine_similarity(vectorizer.transform([question]),matrix).ravel()
    best=int(scores.argmax())
    if scores[best]<threshold:
        return {'status':'abstain','answer':'No sufficiently relevant approved source. Ask a subject-matter owner.','sources':[]}
    d=docs[best]
    return {'status':'answered','answer':d['text'],'sources':[d['id']],'similarity':round(float(scores[best]),4)}
