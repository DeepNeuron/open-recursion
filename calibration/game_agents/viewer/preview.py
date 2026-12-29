"""Progressive enhancement for previews that render HTML without running JavaScript."""
from html import escape

TILES = {"♣": "tree", "≈": "water", "░": "sand", "S": "rock",
         "↑": "agent", "↓": "agent", "←": "agent", "→": "agent"}


def board(frame):
    grid = frame["glyphs"].split("\n\n")[0].splitlines()
    if len(grid) != 9 or any(len(line) != 11 for line in grid):
        return "<p>No map recorded at this step.</p>"
    tiles = "".join(f'<i class="{TILES.get(ch, "land")}">{escape(ch)}</i>'
                    for line in grid for ch in line)
    return f'<div class="board">{tiles}</div>'


def preview(episodes, names):
    """Render a bounded set of frames. Each short example has a full stepper."""
    cards = []
    for i, ep in enumerate(episodes[:8]):
        steps = len(ep["frames"])
        initial = min(ep["first"].values(), default=steps - 1)
        shown = (list(range(steps)) if steps <= 64 else
                 sorted({0, max(0, initial - 1), initial, steps - 1}))
        items = []
        for j, n in enumerate(shown):
            f = ep["frames"][n]
            title = ", ".join(names[k].replace("_", " ").title() for k in f["new"])
            controls = []
            for dest, text in [(j - 1, "Previous"), (j + 1, "Next")]:
                if 0 <= dest < len(shown):
                    controls.append(f'<label for="p{i}-{shown[dest]}">{text}</label>')
                else:
                    controls.append(f'<span>{text}</span>')
            checked = " checked" if n == initial else ""
            items.append(
                f'<input type="radio" name="e{i}" id="p{i}-{n}" class="position"'
                f' aria-label="Step {n}"{checked}>'
                f'<div class="snapshot"><div class="spread"><b>Step {n} / {steps-1}</b>'
                f'<b>{escape(f["action"])}</b></div>{board(f)}'
                f'<div class="spread"><strong>{escape(title) or "Achievements"}</strong>'
                f'<b>{f["count"]} / {len(names)}</b></div>'
                f'<div class="spread">{"".join(controls)}</div></div>')
        if not steps:
            items.append("<p>No frames recorded.</p>")
        cards.append(f'<section><h2>Seed {ep["seed"]}</h2><p>{escape(ep["label"])}'
                     f' · {escape(ep["score"]["stop"])}</p>{"".join(items)}</section>')
    return ('<div id="preview"><h2>Replay snapshots</h2>'
            '<p>Open this file in a browser with JavaScript for full playback. '
            'The yellow arrow marks the player.</p>'
            f'<div class="snapshots">{"".join(cards)}</div></div>')
