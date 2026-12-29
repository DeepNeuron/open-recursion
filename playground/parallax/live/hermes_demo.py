"""Run the real Hermes MCP registry against synthetic reports in a disposable room."""
import argparse
import json
import os
import sys
import tempfile
import threading
from importlib.metadata import version
from pathlib import Path

from .__main__ import server
from .ledger import append, provision, snapshot


def seed(path):
    editor = provision(path, "editor", "human")

    def write(member, seen, kind, text, **fields):
        append(path, member, dict(request="fixture-"+str(seen),
                                  event=dict(type=kind, seen=seen, text=text, **fields)))

    write(editor, 0, "challenge", "Did six independent instruments record the flash?", role="Audit")
    # IDs 2,3,4 trace to North. IDs 5,6,7 trace to South.
    for i, name in enumerate(("alpha", "bravo", "charlie", "delta", "echo", "foxtrot")):
        key = provision(path, name, "ai")
        record = "north-07" if i < 3 else "south-12"
        lineage = {"models": ["family-"+str(i % 2)], "edges": ["read/compare"]}
        if i % 3:
            lineage.update(via=[i+1], retrievers=["bulletin"])
            source = f"Relay of report #{i+1}"
        else:
            lineage.update(roots=[record])
            source = "Raw exposure "+record
        write(key, i+1, "evidence", "Flash detected.", target=1, source=source, lineage=lineage)
    write(editor, 7, "decision", "Count six independent detections.", target=1)
    return editor


def inspect_room(folder, port):
    from tools.mcp_tool import mcp_prefixed_tool_name, register_mcp_servers, shutdown_mcp_servers
    from tools.registry import registry

    config = {"command": sys.executable,
              "args": [str(Path(__file__).with_name("bridge.py").resolve()),
                       "--key-file", str(folder / "critic.key")],
              "env": {"PARALLAX_PORT": str(port)}}

    def invoke(name, **args):
        tool = mcp_prefixed_tool_name("parallax", name)
        data = registry.dispatch(tool, args)
        result = json.loads(data) if isinstance(data, str) else data
        if "error" in result:
            raise RuntimeError(result["error"])
        payload = result["result"]
        return json.loads(payload) if isinstance(payload, str) else payload

    try:
        register_mcp_servers({"parallax": config})
        audit = invoke("council_independence", challenge=1)
        if not audit["complete"] or audit["root_counts"] != {"north-07": 3, "south-12": 3}:
            raise RuntimeError("Fixture lineage mismatch")
        count = len(audit["root_counts"])
        if audit["effective_observers"] != 2 or audit["observers"] != 6:
            raise RuntimeError("Unexpected overlap estimate")
        receipt = invoke("council_contribute", request_id="trace-check", seen=audit["version"],
                         action="dissent", target=8, evidence=2, severity="high",
                         text=f'{audit["observers"]} observers trace to {count} declared source records.',
                         correction="Count each original exposure once.",
                         revisit="Supply another independently acquired exposure.")
        review = invoke("council_review")
        if [row["id"] for row in review["outstanding"]] != [receipt["id"]]:
            raise RuntimeError("Objection missing from review queue")
        return dict(hermes=version("hermes-agent"), scripted=True, audit=audit,
                    receipt=receipt, review=review)
    finally:
        shutdown_mcp_servers()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true", help="Keep the disposable room open for inspection")
    parser.add_argument("--replay", type=Path, help="Write an offline HTML replay of this scripted run")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as root:
        folder = Path(root)
        os.environ["HERMES_HOME"] = str(folder / "hermes")
        db = folder / "demo.sqlite3"
        editor = seed(db)
        (folder / "critic.key").write_text(provision(db, "hermes", "ai"))
        with server(db) as host:
            thread = threading.Thread(target=host.serve_forever, daemon=True)
            thread.start()
            try:
                result = inspect_room(folder, host.server_port)
                result["events"] = snapshot(db, editor)[1]["events"]
                if args.replay:
                    template = Path(__file__).with_name("replay.html").read_text(encoding="utf-8")
                    data = json.dumps(result).replace("<", r"\u003c")
                    with args.replay.open("x", encoding="utf-8") as output:
                        output.write(template.replace("const run=null;", f"const run={data};"))
                print(json.dumps(result, indent=2), flush=True)
                if args.serve:
                    print(f"Temporary room http://127.0.0.1:{host.server_port}", file=sys.stderr)
                    print(f"Temporary editor key {editor}", file=sys.stderr)
                    input("Press Enter to close and erase the demo room. ")
            finally:
                host.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
