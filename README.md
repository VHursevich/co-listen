# Co-listen

A ferry recording came out this morning. It has no listeners yet. How do you recommend something similar to the first person who heard it?

~~~sh
python3 -m radio fixtures/catalog.csv fixtures/plays.csv 2025-02-01 -k 3 queue --seed M
~~~

Try the same command with `--mode listeners` at the end. The collaborative model comes up empty. The hybrid can still find recordings that share the tags river, water, metal or tide. The queue gives both component scores, listener count and the largest overlap with a prior pick.

## A small listening experiment

~~~sh
python3 fixtures/generate.py
python3 -m radio fixtures/catalog.csv fixtures/plays.csv 2025-02-01 -k 3 test
~~~

These are fictional field recordings and simulated plays. A listener belongs to one of six hand-written affinity groups. The generator repeats one listen, inserts brief skips and leaves some people out of the training period. No audio files are included.

| Retrieval | Recall @ 3 | NDCG @ 3 | Catalog coverage |
| --- | ---: | ---: | ---: |
| Listener count | .339 | .245 | .385 |
| Co-listens | .640 | .514 | .923 |
| Tags | .449 | .352 | 1.000 |
| Hybrid | .657 | .521 | .923 |

The four methods see the same 118 eligible listeners, including 14 without history. Two had no eligible new item. Thirty plays of a later release were excluded. The slight lead of the hybrid here could disappear with different tags or another month.

## Replaying a catalog

Use UTF-8 CSV with the exact fixture headers. Tags are space-separated. A listen lasts at least 30 seconds. History ends immediately before the cutoff date. The eligible catalog includes releases on that date. Targets are distinct, previously unheard items played over the next 14 days including the cutoff. The report averages per listener, gives empty predictions zero credit, and separates new and returning listeners.

~~~sh
python3 -m radio fixtures/catalog.csv fixtures/plays.csv 2025-02-01 -k 6 --per-collection 2 --diversity 0.35 queue --listener 27 --seed D
~~~

Listener similarity discounts cosine overlap by common / (common + 2). Tags use cosine similarity of unit-length inverse-document-frequency vectors. Each result list is scaled to its own peak. When both supply candidates, the hybrid gives co-listens 65% of the weight. Otherwise it uses the one available list or falls back to popularity. It then subtracts a diversity penalty proportional to the largest tag similarity to any previous selection. Set diversity to zero to disable reranking. Ties use catalog ID.

The pair index grows quadratically with each listener's distinct history. Use a bounded history for long-running catalogs. The evaluator is intended for offline experiments on modest datasets.

Python 3.10+ and the standard library. Run `python3 -m unittest -v` for the temporal boundaries, retrieval and evaluation tests. The minimal collaborative example remains in example.py.
