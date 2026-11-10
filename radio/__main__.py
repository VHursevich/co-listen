import argparse, csv, json
from datetime import date
from .events import catalog, snapshots
from .retrieve import Radio
from .evaluate import evaluate


def main():
    p = argparse.ArgumentParser(
        description="Reconstruct an audio catalog at a date and rank unheard items."
    )
    p.add_argument("catalog")
    p.add_argument("events")
    p.add_argument("day", type=date.fromisoformat)
    p.add_argument("--horizon", type=int, default=14)
    p.add_argument("--per-collection", type=int)
    p.add_argument("--diversity", type=float, default=0.2)
    p.add_argument("-k", type=int, default=5)
    commands = p.add_subparsers(dest="action", required=True)
    q = commands.add_parser("queue")
    q.add_argument("--listener")
    q.add_argument("--seed", action="append", default=[])
    q.add_argument(
        "--mode", choices=["popular", "listeners", "tags", "hybrid"], default="hybrid"
    )
    commands.add_parser("test")
    args = p.parse_args()
    try:
        items = catalog(args.catalog)
        history, targets, unavailable = snapshots(
            args.events, items, args.day, args.horizon
        )
        radio = Radio(items, history, args.day)
        opts = dict(
            k=args.k, diversity=args.diversity, per_collection=args.per_collection
        )
        if args.action == "queue":
            seeds = set(args.seed) | history.get(args.listener, set())
            result = radio.recommend(seeds, mode=args.mode, **opts)
        else:
            result = dict(
                later_release_plays=unavailable,
                empty_targets=sum(not t for t in targets.values()),
                metrics=list(evaluate(radio, targets, **opts)),
            )
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, csv.Error, OSError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
