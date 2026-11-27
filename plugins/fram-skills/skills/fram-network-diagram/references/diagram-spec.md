# HTML diagram (interactive)

`scripts/build_html.py html-model.json --out fram-network/fram-network.html` writes one self-contained file. It is drawn from `html-model.json`, which Claude writes after every decision is settled.

## html-model.json

```json
{
  "title": "Tea making",
  "functions":  [{"id": "F1", "name": "Boil water", "foreground": true, "scope_area": "Prepare"}],
  "items":      [{"function": "F1", "aspect": "output", "state": "Water boiled", "tier": "evidenced",
                  "timing_only": false, "added": false}],
  "couplings":  [{"state": "Water boiled", "from": "F1", "to": "F2", "aspect": "input", "basis": "exact"}],
  "loose_ends": [{"state": "Kettle", "kind": "no producer", "uses": [["F1", "resource"]],
                  "reason": "outside the boundary: household items", "boundary": true}]
}
```

- `items`: every item of every included function. `timing_only: true` for a Time item shown on the function only. `added: true` for an item the user added in conversation (not in the descriptions). `tier` other than `evidenced` is shown in the panel.
- `couplings` is exactly the coupling table. A `basis` containing "added" or "joined" is drawn dashed.
- `loose_ends`: one per unconnected state, with the recorded reason (or empty if none was recorded; the table then says "no reason recorded"). `boundary: true` only when the recorded disposition or the user's answer says the state is outside the system. That draws a blue ring with the state's name; anything else is a red ring.

## Notation

Hexagon corners: Time top-left, Control top-right, Input left, Output right, Precondition bottom-left, Resource bottom-right. One junction (small circle) per state; the line runs Output -> junction -> each consuming aspect. Filled dot = connected. Blue ring + name = recorded as outside the boundary. Red ring = unconnected, not recorded as outside. Grey dot = aspect not described. Italic text at the Time corner = duration or clock time (no line). Dashed line = coupling made by the user's decision. Dashed hexagon = background function. A corner that holds both an outside item and another unconnected item is drawn red, without a name; the table lists every item.

## Page controls

Drag a hexagon or junction; drag the background to pan; scroll to zoom; click a hexagon for a panel listing its aspects, what feeds each, what it feeds and the recorded reasons; hover a hexagon or junction to highlight its couplings; search box; an "Inputs & outputs only" button (hides Time, Control, Precondition and Resource and their couplings), toggles for blue names, unconnected rings, coupling labels, Time text and corner letters; Fit, Reset layout, Save/Load layout (JSON), Export SVG, light/dark. The layout is remembered in the browser when storage is available. The starting layout orders functions along the coupling chains in rows of five; it does not group by scope area.
