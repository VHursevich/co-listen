"""Fictional listening sessions with a temporal split and cold starts."""

import csv, random
from pathlib import Path


def generate(n=120):
    rng = random.Random(67)
    groups = ["ABCI", "DEFH", "GHIAB", "JKLD", "DFEL", "BEFC"]
    for u in range(n):
        group = rng.choice(groups)
        first, second, third = rng.sample(group, 3)
        if u % 9:
            yield ("2025-01-07", u, first, 60)
            yield ("2025-01-12", u, second, 90)
            yield ("2025-01-25", u, first, 45)
            yield ("2025-01-29", u, third, 3)
        yield ("2025-02-01", u, third if u % 5 else rng.choice("ABCDEFGHIJKLM"), 75)
        if u % 4 == 0:
            yield ("2025-02-04", u, "N", 70)
        if u % 7 == 0:
            yield ("2025-02-05", u, "M", 35)


if __name__ == "__main__":
    with Path(__file__).with_name("plays.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["day", "listener", "recording", "seconds"])
        writer.writerows(generate())
