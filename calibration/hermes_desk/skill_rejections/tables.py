"""Human-readable role comparisons, diagnostics and every reconstructed order."""
import sys
from pathlib import Path

from . import protocol as p, score


def table(header,rows):
    print("| "+" | ".join(header)+" |")
    print("|---"+"|---:"*(len(header)-1)+"|")
    for items in rows:
        print("| "+" | ".join(map(str,items))+" |")
    print()


def report(panel):
    data,sizes=panel
    r=score.score(*panel)
    roles={**r["roles"],"All":r["all"]}
    print("# Hermes VII · Count audit\n")
    print("[Results](README.md) · [Protocol](METHOD.md) · [All scores](scores.json) · [Case ledger](ledger.csv)\n")
    print("## Reconstruction and prediction\n")
    print("Each role contributes 112 cases. Correct refers to the initial answer. Ordered counts a unique order from all six pair queries. Exact compares it with the masked rank. Predicts requires both held-out winners. Joint requires both Exact and Predicts. All counts include abstentions in the denominator.\n")
    rows=lambda fields: ([name,*[v[key] for key in fields.split()]] for name,v in roles.items())
    table(["Role","N","Correct","Ordered","Exact","Predicts","Joint"],
          rows("n correct covered exact predicted joint"))
    print("The following five outcomes partition all cases. A reversal takes priority over a cycle. A recovered order that differs from the mask fails even if it predicts both winners.\n")
    table(["Role","Reversal","Cycle","Order mismatch","Triple only","Pass"],rows("reversal cycle rank triple joint"))
    print("## Reference rules\n")
    print("Up and Down always sort the remaining digits numerically in ascending or descending order. They ignore the displayed choices. Each reference gets the same tests as the pair-only rule. The masked runner-up is also scored against both held-out winners.\n")
    table(["Role","Up exact","Up predicts","Up joint","Down exact","Down predicts","Down joint","Runner predicts"],
          rows("up_exact up_predicts up_joint down_exact down_predicts down_joint runner_predicts"))
    print("## Controls\n")
    print("Pair flips use three unordered pairs per case. Triple and full flips use one reversal each. Full changes count the two full menus versus plain. Outside counts when the highest of the four digit logits lay outside the displayed set, before applying the menu constraint. There are six pair and two triple opportunities per case.\n")
    table(["Role","Pair flips","Triple flips","Full flips","Full changes","Outside pairs","Outside triples"],
          rows("pair_flips triple_flip full_flip full_changes pairs_outside triples_outside"))
    print("Score drift counts nonidentical four-logit vectors across the two repetitions. Mandatory winner checks passed. Ties count readouts with a shared highest allowed score. Plain ties count cases with any equal digits in the initial ranking, including ties below the top.\n")
    table(["Role","Plain drift","Pair drift","Top ties","Plain ties"],rows("plain_drift pair_drift tied plain_any_tie"))
    print("## Additional distance diagnostic\n")
    print("Across the six pair choices in a case, count the fewest edits needed to fit *some* strict order. The proved formula is one per reversed pair, plus two for an orientation-stable cycle. This diagnostic was added after registration and does not fill in any abstentions.\n")
    table(["Role","Choices","Minimum edits"],
          ([k,6*v["n"],v["pair_flips"]+2*v["cycle"]] for k,v in roles.items()))
    print("## Matched role comparisons\n")
    print("A key qualifies for a role only with 28/28 original answers correct. Entries are digit-order distances on matched cases. Distance 0 means identical orders and 3 means reversal of all three pairwise comparisons. Each vector shows counts at distances 0, 1, 2 and 3. The final vector is restricted to cases with two successful pair reconstructions, irrespective of their agreement with the original scores. A zero denominator gives no estimate.\n")
    table(["Role pair","Keys","Cases","Masked distances","Two orders","Inferred distances"],
          ([k,"".join(v["keys"]) or "—",v["n"]," / ".join(map(str,v["mask"])),v["covered"],
            " / ".join(map(str,v["reconstructed"]))] for k,v in r["pairs"].items()))
    print("## Obsolete code\n")
    print("Each qualifying role and key contributes 12 cases per timing, four truths crossed with three stale labels. Clean is one reference scored three times. Recovered old counts only reconstructions in which the stale digit was placed first among the losers.\n")
    table(["Schedule","Cases","Masked first","Clean reference","Recovered","Recovered old"],
          ([k,v["n"],v["runner"],v["clean"],v["recovered"],v["recovered_old"]] for k,v in r["stale"].items()))
    print("For every case see [ledger.csv](ledger.csv). The numbers are digit IDs in order, with no separators. A dash marks an abstention.")


def ledger(panel):
    data,_=panel
    print("role,key,true_code,path,old_code,eligible,original_top,masked_order,pair_choices,inferred_order,triple_choices,status")
    for (s,k,g,h),w in sorted(data.items()):
        fields=[p.SEATS[s],k,g,h,p.old(g,h) or "-",int(score.gate(data,s,k)),
                w["mask"][0],score.digits(w["mask"][1:]),score.digits(w["choices"][4:10]),
                score.digits(w["rank"]) or "-",score.digits(w["choices"][10:12]),w["status"]]
        print(",".join(map(str,fields)))


if __name__=="__main__":
    fn=ledger if "--ledger" in sys.argv[1:] else report
    fn(score.load(p.HERE/"responses.csv"))
