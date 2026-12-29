"""The entire write stage. No assay, file input, clock or experimental seed."""
import json


def encode(h):
    a, b, c, d = f"{h:04b}"
    return {"full": [a+b+c+d, ""], "present": [a, ""],
            "option": [a+str(int(b) ^ int(c)), ""], "dormant": [a, b+c+d]}


def snapshot():
    return json.dumps([encode(h) for h in range(16)], sort_keys=True) + "\n"


if __name__ == "__main__":
    print(snapshot(), end="")
