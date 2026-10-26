from neighbors import Catalog
from collections import Counter, defaultdict
from math import log, sqrt


class Radio:
    def __init__(self, items, history, day):
        self.items = {i: r for i, r in items.items() if r.available <= day}
        if not self.items:
            raise ValueError("empty catalog at cutoff")
        self.history = {u: set(h) for u, h in history.items()}
        if any(s - self.items.keys() for s in self.history.values()):
            raise ValueError("future or missing recording in history")
        self.neighbors = Catalog(self.history.values())
        self.inverted = defaultdict(set)
        for key, item in self.items.items():
            for tag in item.tags:
                self.inverted[tag].add(key)
        weight = {
            t: 1 + log((len(self.items) + 1) / (len(postings) + 1))
            for t, postings in self.inverted.items()
        }
        self.vectors = {}
        for k, r in self.items.items():
            norm = sqrt(sum(weight[tag] ** 2 for tag in sorted(r.tags)))
            self.vectors[k] = {t: weight[t] / norm for t in sorted(r.tags)}

    def cosine(self, a, b):
        return sum(w * self.vectors[b].get(t, 0) for t, w in self.vectors[a].items())

    def content(self, seeds):
        score = Counter()
        for a in sorted(seeds):
            for t, w in self.vectors[a].items():
                for b in self.inverted[t] - seeds:
                    score[b] += w * self.vectors[b][t]
        return score

    def recommend(self, seeds, k=5, mode="hybrid", diversity=0.2, per_collection=None):
        if (
            k < 1
            or not 0 <= diversity <= 1
            or (per_collection is not None and per_collection < 1)
        ):
            raise ValueError("invalid recommendation settings")
        if mode not in ("popular", "listeners", "tags", "hybrid"):
            raise ValueError("unknown model")
        seeds = set(seeds)
        if seeds - self.items.keys():
            raise ValueError("unknown seed")
        collaborative = (
            dict(self.neighbors.recommend(seeds, limit=len(self.items)))
            if mode in ("hybrid", "listeners")
            else {}
        )
        tags = self.content(seeds) if mode in ("hybrid", "tags") else {}
        collab_peak = max(collaborative.values(), default=1)
        tag_peak = max(tags.values(), default=1)
        pool = set(collaborative) | set(tags)
        fallback = mode == "popular" or (mode == "hybrid" and not pool)
        if fallback:
            pool = self.items.keys() - seeds
        weight = 0.65 if collaborative and tags else (1 if collaborative else 0)
        counts = Counter()
        chosen = []
        redundancy = Counter()
        peak = max(self.neighbors.support.values(), default=0)
        while pool and len(chosen) < k:
            best = None
            for key in pool:
                item = self.items[key]
                if per_collection and counts[item.collection] >= per_collection:
                    continue
                via_users = collaborative.get(key, 0) / collab_peak
                via_tags = tags.get(key, 0) / tag_peak
                prior = self.neighbors.support[key] / max(peak, 1)
                relevance = (
                    prior if fallback else weight * via_users + (1 - weight) * via_tags
                )
                score = relevance - (
                    diversity * redundancy[key] if mode == "hybrid" else 0
                )
                if best is None or (-score, key) < best[:2]:
                    best = (
                        -score,
                        key,
                        dict(
                            id=key,
                            name=item.name,
                            score=score,
                            listener_score=via_users,
                            tag_score=via_tags,
                            overlap=redundancy[key],
                            fallback=fallback,
                            support=self.neighbors.support[key],
                        ),
                    )
            if best is None:
                break
            _, key, record = best
            chosen.append(record)
            counts[self.items[key].collection] += 1
            pool.remove(key)
            for other in pool:
                redundancy[other] = max(redundancy[other], self.cosine(key, other))
        return chosen
