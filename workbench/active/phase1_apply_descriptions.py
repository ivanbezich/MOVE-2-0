import json
import re
import pathlib
import yaml

P = pathlib.Path(r"C:\src\move\workbench\active\phase1_description_proposals.json")
ROOT = pathlib.Path(r"C:\src\move\capabilities\skills")
props = json.loads(P.read_text(encoding="utf-8"))

# Manual corrections after review (meaning inversions / truncations in model output)
FIX = {
    "web-extract": "Extracts clean Markdown from URLs with source metadata for research. Use when gathering web content. Never bypasses CAPTCHAs, anti-bot challenges, paywalls, or login walls.",
    "help-me-understand": "Pauses a task to give a jargon-free big-picture snapshot (why, where we stand, what the choice decides), then re-presents the decision. Use when invoked manually or when the user selects \"Help me understand\".",
    "harvest": "Portable MOVE learning harvest (/learn equivalent). Use on milestone or correction triggers: walks 5 Harvest questions, proposes update-first skill/rule/memory deltas under GALILEO 006 and profile_write gates, verifies contracts.",
}
for k, v in FIX.items():
    props[k]["new"] = v
    props[k]["manual_fix"] = True
P.write_text(json.dumps(props, indent=1), encoding="utf-8")

applied = []
for name, v in props.items():
    new = " ".join(v["new"].split())
    assert len(new) <= 250, (name, len(new))
    f = ROOT / name / "SKILL.md"
    raw = f.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    m = re.match(r"^(---\r?\n)(.*?)(\r?\n---)", raw, re.S)
    head, body, tail = m.group(1), m.group(2), m.group(3)
    lines = body.splitlines()
    out, i, done = [], 0, False
    while i < len(lines):
        ln = lines[i]
        if not done and re.match(r"^description:", ln):
            out.append("description: " + json.dumps(new, ensure_ascii=False))
            i += 1
            while i < len(lines) and (lines[i].startswith((" ", "\t")) or lines[i] == ""):
                i += 1
            done = True
            continue
        out.append(ln)
        i += 1
    assert done, name
    newraw = head + nl.join(out) + tail + raw[m.end():]
    fm = yaml.safe_load(nl.join(out))
    assert fm["description"] == new and fm["name"], name
    f.write_bytes(newraw.encode("utf-8"))
    applied.append(name)
print("applied", len(applied))
