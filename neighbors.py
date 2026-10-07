from collections import Counter, defaultdict
from itertools import combinations
from math import sqrt, isfinite


class Catalog:
    def __init__(self, histories):
        self.support = Counter()
        self.shared = defaultdict(Counter)
        for history in histories:
            items = sorted(set(history))
            self.support.update(items)
            for a, b in combinations(items, 2):
                self.shared[a][b] += 1
                self.shared[b][a] += 1

    def recommend(self, heard, *, shrink=2, limit=10):
        if not isfinite(shrink) or shrink < 0 or type(limit) is not int or limit < 0:
            raise ValueError("invalid controls")
        seeds = set(heard)
        scores = Counter()
        for a in sorted(seeds):
            for b, n in self.shared.get(a, {}).items():
                if b in seeds:
                    continue
                cosine = n / sqrt(self.support[a] * self.support[b])
                scores[b] += cosine * n / (n + shrink)
        return sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
