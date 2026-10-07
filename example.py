from neighbors import Catalog

for extra in [0, 2, 10]:
    model = Catalog(["AB", "AB", "AC", "CD"] + ["B"] * extra)
    print(f"{extra} extra listeners")
    for key, score in model.recommend(["A"]):
        print(key, round(score, 3))
