"""Additional descriptive contrasts, calculated after the main outcome was known."""
from collections import Counter
from itertools import combinations, product
from . import protocol as p, score


def contrast(data):
    admitted=[u for u in score.UNITS if score.gate(data,*u)]
    shared=[k for k in p.KEYS if all((s,k) in admitted for s in range(6))]
    hist=Counter(len({data[s,k,g,h]["mask"] for s in range(6)})
                 for k,g,h in product(shared,p.DIGITS,p.PATHS))
    yield "shared "+" ".join(str(hist[i]) for i in range(1,7))
    for same in (False,True):
        n=diff=both=disagree=0
        for s,t in combinations(range(6),2):
            if (p.MODELS[s]==p.MODELS[t])!=same:
                continue
            pair=score.compare(data,admitted,s,t)
            n+=pair["n"]
            diff+=sum(pair["mask"][1:])
            both+=pair["covered"]
            disagree+=sum(pair["reconstructed"][1:])
        yield f"pairs {int(same)} {n} {diff} {both} {disagree}"
    for timing in ("early","late"):
        both=lost=gained=neither=0
        for (s,k,g,h),v in data.items():
            if not h.startswith(timing) or (s,k) not in admitted or not v["rank"]:
                continue
            old=p.old(g,h)
            a=v["mask"][1]==old
            b=v["rank"][0]==old
            both+=a and b
            lost+=a and not b
            gained+=not a and b
            neither+=not a and not b
        yield f"shift {timing} {both} {lost} {gained} {neither}"


if __name__=="__main__":
    print(*contrast(score.load(p.HERE/"responses.csv")[0]),sep="\n")
