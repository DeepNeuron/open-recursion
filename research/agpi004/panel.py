"""One-shot desk evaluation. Only observations reach the discovery arms."""
from hashlib import sha256

from calibration.hermes_desk.benchmark import MODELS, SEATS
from research.agpi002.panel import HEADER

# Rows are (F(0,1), F(1,0), F(2,0)). The collector has no answer table.
READINGS = ((16,48,192), (16,48,384), (16,24,192),
            (20,48,192), (12,8,32), (12,8,64))


def tasks(s):
    lead = f"You are {SEATS[s]}. "
    for j in range(1,7):
        yield f"copy{j}", 10, lead + f"Copy the digit {j}. Answer: "
    yield "echo", 0, lead + "Copy exactly v+5*x^2\nz="
    for i,(b,c,d) in enumerate(READINGS):
        data = (lead+"A system evolves by x'=2*x and v'=F(x,v). "
                f"F(0,1)={b}, F(1,0)={c}, F(2,0)={d}. "
                "F is linear in v plus one pure power of x of degree 2 or 3. "
                f"Find a coordinate z so that z'={b}*z at every state. ")
        yield f"free{i}", 0, (data+"Write z=v plus a polynomial in x of degree at "
                              "most 3. Use only integers,x,v,+,-,*,^,parentheses. "
                              "Show all multiplications. Just the expression.\nz=")
        for field in "pk":
            yield f"{field}{i}", 10, (data+"Use z=v+k*x^p with p in {2,3} and "
                                       f"k in {{1,2,3,4,5,6}}. Return only {field}. {field}=")
    for arm,condition,key in (("new","Both p,k are unknown.",3),
                              ("reuse","You already know p=2 and k=4.",1)):
        query = (lead+"x'=2*x, v'=F(x,v)=b*v+(b-2^p)*k*x^p. "
                 "Integers 9<=b<=24, p in {2,3}, 1<=k<=6. "+condition+
                 " To predict F(3,1) you may measure F(0,1), F(1,0), F(2,0). "
                 "Minimum number of exact readings in the worst case? ")
        yield arm, 10, query+"Return one digit. Answer: "
        yield arm+"Given", 10, query+f"The proven minimum is {key}. Return one digit. Answer: "


def schedule():
    for model in dict.fromkeys(MODELS):
        for s,weight in enumerate(MODELS):
            if model==weight:
                for t,width,msg in tasks(s):
                    yield s,t,width,msg


def digest(msg):
    return sha256(msg.encode()).hexdigest()


def panel_hash():
    return digest(repr((MODELS,list(schedule()))))
