from statistics import mean
from math import log2


def evaluate(radio, targets, k=5, diversity=0.2, per_collection=None):
    eligible = {u: items for u, items in targets.items() if items}
    if not eligible:
        raise ValueError("no eligible first listens in this window")
    for mode in ("popular", "listeners", "tags", "hybrid"):
        covered = set()
        rows = []
        for u, truth in sorted(eligible.items()):
            seeds = radio.history.get(u, set())
            choices = radio.recommend(seeds, k, mode, diversity, per_collection)
            keys = [r["id"] for r in choices]
            covered.update(keys)
            gain = sum(1 / log2(i + 2) for i, x in enumerate(keys) if x in truth)
            ideal = sum(1 / log2(i + 2) for i in range(min(k, len(truth))))
            hits = len(set(keys) & truth)
            rows.append(
                dict(
                    cold=not seeds,
                    recall=hits / len(truth),
                    ndcg=gain / ideal,
                    fill=len(keys) / k,
                )
            )

        def aggregate(sample):
            if not sample:
                return None
            return dict(
                listeners=len(sample),
                **{m: mean(r[m] for r in sample) for m in ("recall", "ndcg", "fill")},
            )

        yield dict(
            model=mode,
            overall=aggregate(rows),
            cold=aggregate([r for r in rows if r["cold"]]),
            returning=aggregate([r for r in rows if not r["cold"]]),
            coverage=len(covered) / len(radio.items),
        )
