# Co-listening without ratings

Two listeners both played A and B. Ten more people played B alone. Should B still be the closest neighbor of A?

Run `python3 example.py` and change the number of listeners for each recording. The example uses fictional catalog numbers and no external files.

Each input row is one listener’s iterable of recording IDs. Replaying a recording has no extra weight. Candidate similarity is cosine overlap multiplied by a support discount of `common / (common + shrink)`. Contributions from several seeds add. Already heard recordings stay out of the results.

This baseline enumerates pairs within each listener history, so a few very long histories can dominate runtime. Missing seeds yield no recommendations. Use `python3 -m unittest` to check exclusion and duplicate invariance.
