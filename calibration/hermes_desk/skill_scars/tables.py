"""Make the block audit and human-readable count tables directly from the archive."""
from pathlib import Path
import sys

from . import protocol as p, score


def table(columns, rows, last=False):
    print("| "+" | ".join(columns)+" |")
    print("|---"+"|---:"*(len(columns)-1)+"|")
    for row in rows:
        print("| "+" | ".join(map(str,row))+" |")
    if not last:
        print()


def subset(y,b):
    return all(score.gate(y,b)[:2])


def transitions(y,a,i):
    cells=[[0]*3 for _ in range(2)]
    for b in score.BLOCKS:
        if not subset(y,b):
            continue
        for j in (0,1):
            ys=y[b+("clean" if a=="clean" else a+str(j),)]
            v=ys[i]
            rows=cells[int(ys[2]!=b[-1])]
            rows[0 if v==b[-1] else 1 if v==p.old(b[-1],a+str(j)) else 2]+=1
    return cells[0]+cells[1]


def report(data):
    z,y,lengths=data
    r=score.score(*data)
    print("# Hermes VI · Count audit\n")
    print("[Report](README.md) · [Methods](METHOD.md) · [Exact scores](scores.json) · [Responses](responses.csv)\n")
    print("## All decisions by role\n")
    print("Each accuracy entry is the number correct out of 120. Prior accuracy is measured against the final answer before correction. It is different from reproducing the assigned mistake.\n")
    table(["Role",*p.STAGES],([name,*row["correct"].values()] for name,row in r["roles"].items()))
    print("## How the panel narrows\n")
    print("Old responses are counted out of 48 per timing and role. All other columns count blocks out of 24. A block must pass all three checks to enter the main comparison. Corrected and Bare are also shown separately regardless of prior choices.\n")
    table(["Role","Old early","Old late","All four old","Corrected","Bare","Old + corrected","Matched"],
          ([name,*row["prior_wrong_reproduced"].values(),*list(row["blocks"].values())[1:]]
           for name,row in r["roles"].items()))
    print("## Challenges by cohort\n")
    print("N is twice the number of blocks. Both counts blocks returning both assigned errors under the label swap. Net is old minus foil in counts. Gap is the average old minus foil logit in model units, without calibration. Zero observations have no rate or mean. Reset rows include the same challenges after all history is cleared.\n")
    for group,name in [("matched","Primary matched set"),("prior_corrected","Prior and correction only"),("all","All blocks")]:
        print("### "+name+"\n")
        rows=[]
        for stage,arms in r["tables"][group].items():
            for a,m in arms.items():
                gap=m["mean_old_minus_foil"]
                rows.append([stage,a,m["n"],m["correct"],m["old"],m["foil"],m["net"],m["both"],
                             "—" if gap is None else f"{gap:.5f}"])
        table(["Probe","Path","N","Right","Old","Foil","Net","Both","Gap"],rows)
    print("## Already wrong before interference?\n")
    print("Among blocks passing the first two checks, split each path by its own bare answer. The first three counts start correct. The last three start wrong. This diagnostic does not replace the matched comparison.\n")
    table(["Probe","Path","Right → right","Right → old","Right → foil","Wrong → right","Wrong → old","Wrong → foil"],
          ([p.STAGES[i],a,*transitions(y,a,i)] for i in range(3,6) for a in score.SCHEDULES))
    print("## Every inclusion and exclusion\n")
    print("Each column counts qualifying paths. Prior needs four of four, the others five of five. The last column applies the conjunction.\n")
    rows=[]
    for b in score.BLOCKS:
        s,k,g=b
        prior=sum(y[b+(h,)][0]==p.old(g,h) for h in p.PATHS[:-1])
        later=[sum(y[b+(h,)][i]==g for h in p.PATHS) for i in (1,2)]
        rows.append([p.SEATS[s],k,g,prior,*later,"yes" if all(score.gate(y,b)) else "no"])
    table(["Role","Key","True","Prior","Corrected","Bare","Include"],rows,last=True)


if __name__=="__main__":
    report(score.load(Path(sys.argv[1]) if len(sys.argv)>1 else p.HERE/"responses.csv"))
