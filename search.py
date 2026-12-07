"""Type-ahead place search: name / alias / area matching with typo tolerance."""

import difflib
import re


def _norm(text):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", str(text).lower()).split())


def _score(query, name, info):
    best = 0
    for text in [_norm(name)] + [_norm(a) for a in info["aliases"]]:
        if text == query:
            best = max(best, 100)
        elif text.startswith(query):
            best = max(best, 90)
        elif all(any(t.startswith(q) for t in text.split()) for q in query.split()):
            best = max(best, 80)
        elif query in text:
            best = max(best, 70)
        elif difflib.SequenceMatcher(None, query, text).ratio() >= 0.78:
            best = max(best, 50)
    if not best and query in _norm(info["area"]):
        best = 40
    return best


def search(query, locations, limit=8):
    """[(label, name), ...] best matches first; popular places when the box is empty."""
    query = _norm(query)
    if not query:
        names = list(locations)[:limit]
    else:
        ranked = sorted(((-_score(query, n, i), n) for n, i in locations.items()))
        names = [n for s, n in ranked if s < 0][:limit]
    return [("{}  ·  {}".format(n, locations[n]["area"]), n) for n in names]
