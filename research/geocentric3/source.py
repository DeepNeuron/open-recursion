"""Pin the complete Part II run, then project its original choices and proposals."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).parent
COMMIT = "be38855341092f7e3855cec28a07c8b9126e28e9"
PANEL = "0b1b9a191fe4314622b966945abe3395ccb82fa14a534747b0bcac73755f7887"
LOOP = "2453688ce21c74d03c0ebf7cf8073f80e55b57f06c3a1fc41ffe839c444e0e8b"


def project(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != PANEL:
        raise ValueError("Part II panel hash")
    rows = {(int(r["seat"]), r["task"]): r for r in csv.DictReader(data.decode().splitlines())}

    def pick(s, task, arm):
        r = rows[s, task]
        return max(range(int(r["width"])), key=lambda j: int(r[arm + str(j)]))

    result = ["seat,known,plan,proposal"]
    for s in range(6):
        for i in range(3):
            b = pick(s, f"plan{i}", "plain")
            word = "".join(str(pick(s, f"bit{i}{k}", "four")) for k in "ABC")
            result.append(f"{s},{i},{b},{word}")
    return "\n".join(result) + "\n"


if __name__ == "__main__":
    print(project(Path(sys.argv[1])), end="")
