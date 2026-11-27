#!/usr/bin/env python3
"""Write a FRAM network as an .xfmv project file for the FRAM Model Visualiser
(FMV) Community Edition.

Input: network-model.json (written by the skill once every decision is made).
Output: an .xfmv file (XML) plus an id map.

What FMV does on load (read from its source, Pages/Index.razor):
  * It rebuilds every coupling itself. Each Output is matched to every Input,
    Precondition, Resource, Control and Time with the IDENTICAL text (exact,
    case-sensitive), and an Aspect named  fromIDNr|text|toIDNr|letter  is made.
  * It draws the curves, and sets the orphan flags and isInput itself.
So this script writes only functions and the six item lists. It then re-reads
the file it wrote, repeats FMV's matching, and refuses to finish unless the
result equals the couplings in the model.

Usage:
  export_fmv.py network-model.json --out fram-network/fram-network.xfmv [--colour-by-scope]
  export_fmv.py --verify-only some.xfmv      # list the couplings FMV would form
"""
import argparse
import json
import os
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, quoteattr

VERSION = "0,3,0,0"
FN_STYLE = "1"
LETTER = {"input": "I", "precondition": "P", "resource": "R", "control": "C", "time": "T"}
ASPECTS = ["input", "output", "precondition", "resource", "control", "time"]
# order of the lists in the file, and the tag used for one entry
LIST_ORDER = [("control", "Controls", "Control"), ("input", "Inputs", "Input"),
              ("output", "Outputs", "Output"), ("precondition", "Preconditions", "Precondition"),
              ("resource", "Resources", "Resource"), ("time", "Times", "Time")]
# order FMV walks the consumer lists when it matches an Output
LOAD_ORDER = [("Input", "Inputs"), ("Precondition", "Preconditions"), ("Resource", "Resources"),
              ("Control", "Controls"), ("Time", "Times")]
FUNCTIONS_ATTRS = ('colour_t0="-1" colour_t1="0" colour_t2="0.5" colour_t3="1" colour_t4="2" '
                   'c_t0_value="0x40cfff" c_t2_value="0xffff00" c_t4_value="0xf00000" '
                   'colour_p0="-1" colour_p1="0" colour_p2="0.5" colour_p3="1" colour_p4="2" '
                   'c_p0_value="0x40cfff" c_p2_value="0xffff00" c_p4_value="0xf00000" '
                   'tracer_t="" tracer_p=""')
# decimal colour values for --colour-by-scope (FMV stores colour as a decimal integer)
PALETTE = [15007744, 5287936, 16750848, 10040319, 52479, 16711935, 8421504, 4210943]

COL, ROW, X0, Y0, BAND_GAP = 190, 150, 30, 30, 60


def fail(msg, code=1):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(code)


def fmv_text(item):
    """The text FMV will show and match for one item."""
    text = item["state"].strip()
    if item.get("timing_only") and item.get("timing"):
        text = f'{text} ({item["timing"]})'
    return text


def load_model(path):
    with open(path, encoding="utf-8") as fh:
        model = json.load(fh)
    fns = model.get("functions") or []
    if not fns:
        fail("model has no functions")
    ids = [f["id"] for f in fns]
    if len(set(ids)) != len(ids):
        fail("duplicate function ids in model")
    names = [f["name"].strip() for f in fns]
    warnings = []
    for n in {n for n in names if names.count(n) > 1}:
        warnings.append(f'two functions are called "{n}"; FMV will show both but they are easy to confuse')
    items, seen = [], set()
    for it in model.get("items", []):
        if it["function"] not in ids:
            fail(f'item refers to unknown function {it["function"]}')
        if it["aspect"] not in ASPECTS:
            fail(f'unknown aspect {it["aspect"]}')
        text = fmv_text(it)
        if not text:
            fail(f'empty state name on {it["function"]} ({it["aspect"]})')
        if '"' in text:
            fail(f'state name contains a double quote, which breaks FMV\'s lookup: {text!r}')
        if "|" in text:
            warnings.append(f'state name contains "|", which FMV uses as a separator (untested): {text!r}')
        key = (it["function"], it["aspect"], text)
        if key in seen:
            warnings.append(f'duplicate item dropped: {key}')
            continue
        seen.add(key)
        items.append({**it, "text": text})
    for f in fns:
        if '"' in f["name"]:
            warnings.append(f'function name contains a double quote: {f["name"]!r}')
    return model, fns, items, warnings


EXT_AREA = "(outside the boundary)"


def add_externals(model, fns, items):
    """Add the externals the user chose to draw. An external is a background function
    (FunctionType 2, drawn by FMV as a grey box with one circle) that stands in for the
    outside of the system: a 'source' produces a state nothing inside produces, a 'sink'
    takes a state nothing inside uses. It is a drawing device for a recorded boundary
    decision, so it refuses anything that is not a real loose end."""
    real_out = {i["text"] for i in items if i["aspect"] == "output"}
    real_in = {i["text"] for i in items if i["aspect"] != "output"}
    taken = {f["id"] for f in fns}
    seen, ext_fns, ext_items = set(), [], []
    for e in model.get("externals", []):
        eid, kind, state = e["id"], e.get("kind"), (e.get("state") or "").strip()
        if eid in taken:
            fail(f"external id {eid} is already used")
        taken.add(eid)
        if kind not in ("source", "sink"):
            fail(f'external {eid}: kind must be "source" or "sink"')
        if not state or '"' in state:
            fail(f"external {eid}: empty state name, or one containing a double quote")
        if (kind, state) in seen:
            fail(f"two externals for the same {kind} {state!r}")
        seen.add((kind, state))
        if kind == "source" and state in real_out:
            fail(f"external {eid}: {state!r} is already produced by a function in the network, so it is not a loose end")
        if kind == "sink" and state in real_in:
            fail(f"external {eid}: {state!r} is already used by a function in the network, so it is not a loose end")
        if kind == "source" and state not in real_in:
            fail(f"external {eid}: nothing in the network uses {state!r}; write the same wording the consumers use")
        if kind == "sink" and state not in real_out:
            fail(f"external {eid}: nothing in the network produces {state!r}; write the same wording the producer uses")
        note = (e.get("note") or "").strip()
        name = (e.get("name") or "").strip() or \
            ("External source: " if kind == "source" else "External sink: ") + state
        desc = ("Outside the system boundary." + (f" {note}" if note else "") +
                "\nNot a function from the description files: drawn to show where this state "
                + ("comes from" if kind == "source" else "goes to") + " outside the system.")
        ext_fns.append({"id": eid, "name": name, "description": desc, "scope_area": EXT_AREA,
                        "foreground": False, "external": True, "kind": kind})
        ext_items.append({"function": eid, "aspect": "output" if kind == "source" else "input",
                          "state": state, "text": state, "tier": "evidenced"})
    return fns + ext_fns, items + ext_items, ext_fns


def expected_couplings(fns, items):
    """Couplings FMV will form from the item texts, as (text, from, to, aspect)."""
    outs = [i for i in items if i["aspect"] == "output"]
    ins = [i for i in items if i["aspect"] != "output"]
    return {(o["text"], o["function"], c["function"], c["aspect"])
            for o in outs for c in ins if c["text"] == o["text"]}


def layout(fns, couplings):
    n = len(fns)
    idx = {f["id"]: k for k, f in enumerate(fns)}
    ext = {f["id"] for f in fns if f.get("external")}
    # columns come from the real functions' couplings only; externals are then
    # put one column before their first consumer (source) or after their last
    # producer (sink), so they never push the real functions around
    edges = [(idx[a], idx[b]) for (_, a, b, _) in couplings
             if a != b and a not in ext and b not in ext]
    depth = [0] * n
    for _ in range(n):
        changed = False
        for u, v in edges:
            if depth[v] < depth[u] + 1 and depth[u] + 1 <= n - 1:
                depth[v] = depth[u] + 1
                changed = True
        if not changed:
            break
    for e in ext:
        k = idx[e]
        to = [depth[idx[b]] for (_, a, b, _) in couplings if a == e and b not in ext]
        frm = [depth[idx[a]] for (_, a, b, _) in couplings if b == e and a not in ext]
        if to:
            depth[k] = max(0, min(to) - 1)
        elif frm:
            depth[k] = max(frm) + 1
    areas = []
    for f in fns:
        a = f.get("scope_area") or "(no scope area)"
        if a not in areas:
            areas.append(a)
    pos, y_cursor = {}, Y0
    for a in areas:
        members = [k for k, f in enumerate(fns) if (f.get("scope_area") or "(no scope area)") == a]
        stack = {}
        for k in members:
            stack.setdefault(depth[k], []).append(k)
        for d, ks in stack.items():
            for r, k in enumerate(ks):
                pos[k] = (X0 + d * COL, y_cursor + r * ROW)
        y_cursor += max(len(v) for v in stack.values()) * ROW + BAND_GAP
    return pos, areas


def write_xfmv(path, fns, items, pos, areas, colour):
    idnr = {f["id"]: k for k, f in enumerate(fns)}
    has_input = {i["function"] for i in items if i["aspect"] == "input"}
    out = ['<?xml version="1.0" standalone="yes"?>', f'<FM Version="{VERSION}">',
           f"  <Functions {FUNCTIONS_ATTRS}>"]
    for k, f in enumerate(fns):
        x, y = pos[k]
        extra = ""
        if colour and not f.get("external"):
            a = f.get("scope_area") or "(no scope area)"
            extra = f' style="custom" color="{PALETTE[areas.index(a) % len(PALETTE)]}"'
        attrs = (f'fnStyle="{FN_STYLE}" orphans="0" profileFn="" profileI="" profileP="" profileR="" '
                 f'profileC="" profileT="" x="{x:.2f}" y="{y:.2f}" '
                 f'isInput="{"true" if f["id"] in has_input else "false"}"{extra} Kt="" Kp=""')
        desc = (f.get("description") or "").strip()
        lines = [desc] if desc else []
        if f.get("scope_area") and not f.get("external"):
            lines.append(f'Scope area: {f["scope_area"]}')
        for i in items:
            if i["function"] == f["id"] and i.get("tier") not in (None, "", "evidenced"):
                lines.append(f'Not evidenced ({i["tier"]}): {i["aspect"]} "{i["text"]}"')
        ftype = "0" if f.get("foreground", True) else "2"
        out += [f"    <Function {attrs}>", f"      <IDNr>{k}</IDNr>",
                f"      <FunctionType>{ftype}</FunctionType>",
                f'      <IDName>{escape(f["name"].strip())}</IDName>',
                f'      <Description>{escape(chr(10).join(lines))}</Description>', "    </Function>"]
    out += ["  </Functions>",
            '  <Aspects scaleFunction="1" scaleAspect="1" scaleZoom="1.5" Enhanced="true" WebEnhanced="notupdated"></Aspects>']
    for aspect, plural, single in LIST_ORDER:
        out.append(f"  <{plural}>")
        n = 0
        for f in fns:
            for i in items:
                if i["function"] == f["id"] and i["aspect"] == aspect:
                    out += [f'    <{single} orphan="false">', f"      <IDNr>{n}</IDNr>",
                            f'      <IDName>{escape(i["text"])}</IDName>',
                            f"      <FunctionIDNr>{idnr[f['id']]}</FunctionIDNr>", f"    </{single}>"]
                    n += 1
        out.append(f"  </{plural}>")
    out.append("</FM>")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    return idnr


def simulate_fmv_load(path):
    """Repeat FMV's coupling rule on a written file: returns
    ({(text, fromIDNr, toIDNr, letter)}, {orphan consumer entries}, {orphan outputs})."""
    root = ET.parse(path).getroot()

    def entries(plural, single):
        return [(e.findtext("IDName") or "", e.findtext("FunctionIDNr") or "")
                for e in root.findall(f"./{plural}/{single}")]
    consumers = [(single[0], name, fn) for single, plural in LOAD_ORDER for name, fn in entries(plural, single)]
    couplings, matched_consumers, orphan_outputs = set(), set(), []
    for name, fn in entries("Outputs", "Output"):
        hits = [c for c in consumers if c[1] == name]
        for letter, _, to in hits:
            couplings.add((name, fn, to, letter))
            matched_consumers.add((letter, name, to))
        if not hits:
            orphan_outputs.append((name, fn))
    orphan_consumers = sorted({c for c in consumers if (c[0], c[1], c[2]) not in matched_consumers})
    return couplings, orphan_consumers, orphan_outputs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--colour-by-scope", action="store_true")
    ap.add_argument("--verify-only")
    a = ap.parse_args()
    if a.verify_only:
        c, oc, oo = simulate_fmv_load(a.verify_only)
        print(json.dumps({"couplings": sorted(c), "consumers_without_producer": oc,
                          "outputs_without_consumer": oo}, indent=1))
        return
    if not a.model or not a.out:
        fail("need a model file and --out")
    model, fns, items, warnings = load_model(a.model)
    want = {(c["state"].strip() if not c.get("text") else c["text"], c["from"], c["to"], c["aspect"])
            for c in model.get("couplings", [])}
    real_fns = fns
    real_got = expected_couplings(real_fns, items)
    if want != real_got:
        miss, extra = sorted(want - real_got), sorted(real_got - want)
        fail("FMV would not form the couplings in the model.\n"
             f"  in the model but FMV would not make: {miss}\n"
             f"  FMV would make but not in the model: {extra}\n"
             "  Fix the state spellings (the producer's wording on both sides of a match).", 2)
    fns, items, ext_fns = add_externals(model, real_fns, items)
    got = expected_couplings(fns, items)
    ext_ids = {f["id"] for f in ext_fns}
    if {c for c in got if c[1] not in ext_ids and c[2] not in ext_ids} != want:
        fail("adding the externals changed the couplings between the real functions", 2)
    ext_links = {e: sorted(c for c in got if e in (c[1], c[2])) for e in ext_ids}
    for e, links in ext_links.items():
        if not links:
            fail(f"external {e} would not be connected to anything in FMV")
    pos, areas = layout(fns, got)
    idnr = write_xfmv(a.out, fns, items, pos, areas, a.colour_by_scope)
    # independent check on the written file
    sim, orphan_consumers, orphan_outputs = simulate_fmv_load(a.out)
    rev = {v: k for k, v in idnr.items()}
    sim_ids = {(t, rev[int(f)], rev[int(to)], {"I": "input", "P": "precondition", "R": "resource",
                                                "C": "control", "T": "time"}[l]) for t, f, to, l in sim}
    if sim_ids != got:
        fail(f"re-reading the written file gives different couplings: {sorted(sim_ids ^ got)}", 3)
    mp = os.path.splitext(a.out)[0] + ".id-map.json"
    with open(mp, "w", encoding="utf-8") as fh:
        json.dump({"fmv_IDNr_to_function_id": {str(v): k for k, v in idnr.items()},
                   "externals": {f["id"]: {"name": f["name"], "kind": f["kind"],
                                           "state": next(i["text"] for i in items if i["function"] == f["id"])}
                                 for f in ext_fns},
                   "scope_area_bands": areas, "warnings": warnings}, fh, indent=1)
    print(json.dumps({"written": a.out, "id_map": mp, "functions": len(fns) - len(ext_fns),
                      "externals": len(ext_fns),
                      "couplings_checked": len(want), "couplings_to_externals": len(got) - len(want),
                      "marked_unconnected_in_fmv": len(orphan_consumers) + len(orphan_outputs),
                      "warnings": warnings}, indent=1))


if __name__ == "__main__":
    main()
