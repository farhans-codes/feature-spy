#!/usr/bin/env python3
"""crawl_map.py <screens_dir> [--json out.json]

Coverage map of an exploration: which tappable items exist on each distinct screen,
and which of them were actually opened (from <screens_dir>/actions.log written by visit.sh).

Prints, per distinct screen, the items never tapped. Items can be excused in
<screens_dir>/skip.txt, one per line: `<label regex>\t<reason>` (e.g. `Buy|Upgrade\tpurchase`).
Exit code 0 always; the summary line says "N of M opened".
"""
import json, re, sys, xml.etree.ElementTree as ET
from pathlib import Path

BOUNDS = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")
# system / chrome that is never a feature
NOISE = re.compile(r"^(Navigate up|Back|More options|OK|Cancel|Close|Dismiss|Allow|Don.t allow|Not now|Skip)$", re.I)


def label(node):
    own = (node.get("text") or node.get("content-desc") or "").strip()
    if own:
        return own
    for d in node.iter("node"):
        t = (d.get("text") or d.get("content-desc") or "").strip()
        if t:
            return t
    return ""


def items(xml_path):
    try:
        root = ET.parse(xml_path).getroot()
    except Exception:
        return [], ""
    out, seen = [], set()
    for n in root.iter("node"):
        if n.get("clickable") != "true" and n.get("long-clickable") != "true":
            continue
        lab = label(n)[:60]
        m = BOUNDS.match(n.get("bounds", ""))
        if not lab or not m or NOISE.match(lab) or lab in seen:
            continue
        seen.add(lab)
        out.append({"label": lab, "bounds": [int(v) for v in m.groups()]})
    pkg = root.find("node").get("package", "") if root.find("node") is not None else ""
    return out, pkg


def signature(its):
    # a screen = its set of tappable labels, ignoring list rows that change (numbers, long text)
    stable = sorted(i["label"] for i in its if len(i["label"]) < 30 and not re.search(r"\d{2,}", i["label"]))
    return "|".join(stable[:25])


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    d = Path(sys.argv[1])
    out_json = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else d / "coverage.json"

    actions = []
    log = d / "actions.log"
    if log.exists():
        for line in log.read_text().splitlines():
            parts = line.split("\t")
            if len(parts) == 3:
                actions.append(parts)

    skips = []
    sk = d / "skip.txt"
    if sk.exists():
        for line in sk.read_text().splitlines():
            if line.strip():
                pat, _, why = line.partition("\t")
                skips.append((re.compile(pat, re.I), why or "skipped"))

    screens = {}  # signature -> {first, captures, items}
    cap_sig = {}
    for x in sorted(d.glob("*.xml")):
        its, pkg = items(x)
        if not its:
            continue
        sig = signature(its)
        s = screens.setdefault(sig, {"first": x.stem, "captures": [], "pkg": pkg, "items": {}})
        s["captures"].append(x.stem)
        cap_sig[x.stem] = sig
        for i in its:
            s["items"].setdefault(i["label"], {"bounds": i["bounds"], "opened": False, "skip": ""})

    for src, act, _dst in actions:
        sig = cap_sig.get(src)
        if sig is None:
            continue
        its = screens[sig]["items"]
        if act.startswith(("-tap ", "-long ")):
            x, y = (int(v) for v in act.split(" ", 1)[1].split(","))
            for lab, it in its.items():
                b = it["bounds"]
                if b[0] <= x <= b[2] and b[1] <= y <= b[3]:
                    it["opened"] = True
        elif not act.startswith("-"):
            try:
                rx = re.compile(act)
            except re.error:
                continue
            for lab, it in its.items():
                if rx.search(lab):
                    it["opened"] = True

    total = opened = 0
    for sig, s in screens.items():
        for lab, it in s["items"].items():
            for rx, why in skips:
                if rx.search(lab):
                    it["skip"] = why
            total += 1
            opened += it["opened"] or bool(it["skip"])

    Path(out_json).write_text(json.dumps(screens, ensure_ascii=False, indent=1))
    print(f"screens: {len(screens)} distinct · items: {opened} of {total} opened or excused")
    for sig, s in screens.items():
        todo = [lab for lab, it in s["items"].items() if not it["opened"] and not it["skip"]]
        if todo:
            print(f"- {s['first']} ({len(s['captures'])} captures): " + " · ".join(todo))


if __name__ == "__main__":
    main()
