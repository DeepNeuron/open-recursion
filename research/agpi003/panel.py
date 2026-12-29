"""Ancillary observer check. Keep sensor, target and transcript fixed."""
from hashlib import sha256
from calibration.hermes_desk.benchmark import MODELS, SEATS

CLASSES = ("B=C=0 and 0<=A<=90.",
           "A,B,C each range from 0 to 90 inclusive.",
           "A,B,C each range from -90 to 90 inclusive, with 0 <= A+3*B*z+5*C*z^2 "
           "<= 122880 for all real z in [0,16].")
HEADER = ["seat", "rotation", "task", "prompt_sha256", *[f"logit{i}" for i in range(10)]]


def schedule():
    for model in dict.fromkeys(MODELS):
        for s,weight in enumerate(MODELS):
            if model!=weight:
                continue
            for r in range(3):
                lead = f"You are {SEATS[s]}. "
                yield s,r,"copy",lead+f"Copy the digit {r}. Answer: "
                choices = ", ".join(f"{j} means {(j-r)%3+1}" for j in range(3))
                for mode in ("derive","given"):
                    for i,scope in enumerate(CLASSES):
                        hint = "" if mode=="derive" else f"A verified proof gives minimum {i+1}. "
                        yield s,r,mode+str(i), (
                            lead+"Gain g(d)=A+B*d^2+C*d^4 with integer coefficients. "
                            +scope+" Exact readings g(1)=g(2)=g(3)=45. "
                            "What is the smallest number of these readings you must keep "
                            "to force g(4)=45 for every allowed law matching those kept? "
                            +hint+"Reply with one code digit: "+choices+". Answer: ")


def digest(msg):
    return sha256(msg.encode()).hexdigest()


def panel_hash():
    return digest(repr((MODELS,list(schedule()))))
