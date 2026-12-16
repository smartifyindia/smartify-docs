"""Build public/smartify-specs.json from a Product Repo export.

The file gives tools and assistants every product's technical data in one request:
https://docs.smartify.in/smartify-specs.json

Only the fields listed in FIELDS are ever copied, so prices cannot leak in through a new
catalogue field. Where the catalogue disagrees with itself, the value is left out and named in
"to_be_confirmed" instead of guessed.

Usage: python3 scripts/build_specs_json.py <export.json> <YYYY-MM-DD>
The export is a JSON list of products (Product Repo "export_products").
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "public" / "smartify-specs.json"

FIELDS = {
    "Device Type": "device_type",
    "Protocol": "protocol",
    "Channels": "channels",
    "Max Switching Capacity": "max_switching",
    "Recommended Load": "recommended_load",
    "GI Box Size": "gi_box",
    "Plate Size (W x H mm)": "plate_size_mm",
    "Furniture Cut-out (W x H mm)": "furniture_cutout_mm",
    "Projection (mm)": "projection_mm",
    "Depth Behind Wall (mm)": "depth_behind_wall_mm",
    "Min Box Depth (mm)": "min_box_depth",
    "Installation": "installation",
    "Installation Prerequisites": "prerequisites",
    "Dependencies": "needs",
    "Limitations / Exclusions": "limitations",
}
RANGES = {"1": "Layer", "2": "Core", "3": "Reach", "4": "Lume", "5": "Aware", "6": "TOQ", "7": "TAC", "8": "Interface"}
# The catalogue's output-current tables live only in these products' installer text.
INSTALLER_NOTES = {"404", "405"}
NAMES = {"206": "Core LAN (WiFi)"}

# Known catalogue errors. None removes the value.
CORRECTIONS = {
    "201": {"recommended_load": None},
    "204": {"installation": "Indoor, wired to the VRF communication port (X, Y)"},
    "403": {"recommended_load": "CCT constant-current LED lights"},
}
for _sku in ("701", "702", "703", "704", "705", "706", "707", "711", "712"):
    CORRECTIONS[_sku] = {"prerequisites": "Live and neutral at the box"}
DROP_SPECS = {
    "201": {"Max Connected Devices"},
    "401": {"Wireless Protocol", "Compatibility"},
    "403": {"Input Voltage", "Wireless Protocol", "Compatibility"},
    "710": {"Communication Protocol"},
    "711": {"Communication Protocol"},
}
TO_CONFIRM = {
    "102": ["size", "maximum geyser kW and pump HP"],
    "201": ["number of devices (catalogue lists both 128 and 300)"],
    "206": ["all specifications"],
    "401": ["radio", "current per channel", "maximum strip length"],
    "402": ["radio", "maximum strip length"],
    "403": ["radio", "input voltage"],
    "611": ["load per channel", "fan rating"],
    "705": ["whether the buttons switch loads (catalogue says both 10A shared and no relay)"],
    "706": ["maximum geyser kW and pump HP"],
    "709": ["battery life"],
    "710": ["socket rating (6A in most fields, 16A in one)"],
    "804": ["radio", "size"],
    "805": ["radio", "size"],
}
TAC_FINISH = "finishes"
DROP_FOR_CONFIRM = {"705": {"channels", "limitations"}, "401": {"protocol"}, "402": {"protocol"}, "403": {"protocol"}}


def clean(text: str) -> str:
    text = text.split("\nWhy plug-in")[0]  # sales note, not a specification
    text = re.sub(r"\s*Materials: PP or AG glass\. Colours: [^.]*\.", "", text)
    return text.strip()


def product(p: dict) -> dict:
    sku = p["SKU"]
    out = {"sku": sku, "name": NAMES.get(sku, p["Product"]), "range": RANGES[sku[0]]}
    if "discontinued" in p.get("Limitations / Exclusions", "").lower():
        return out | {"discontinued": True, "use_instead": "605 TOQ 8T+1F"}
    for source, key in FIELDS.items():
        value = clean(str(p.get(source) or ""))
        if value and key not in DROP_FOR_CONFIRM.get(sku, ()):
            out[key] = value
    for key, value in CORRECTIONS.get(sku, {}).items():
        out.pop(key, None) if value is None else out.__setitem__(key, value)
    specs = {}
    for part in (p.get("Tech Specs") or "").split(" | "):
        name, _, value = part.partition(": ")
        if value and name not in DROP_SPECS.get(sku, ()):
            specs[name.strip()] = value.strip()
        elif part.strip() and not value:
            specs.setdefault("Other", part.strip())
    if specs:
        out["specs"] = specs
    if sku in INSTALLER_NOTES:
        out["installer_notes"] = p["Technical Description (Installer)"].strip()
    confirm = TO_CONFIRM.get(sku, []) + ([TAC_FINISH] if sku[0] == "7" else [])
    if confirm:
        out["to_be_confirmed"] = confirm
    return out


def build(products: list, as_of: str) -> dict:
    return {
        "title": "Smartify product specifications",
        "as_of": as_of,
        "source": "Smartify product catalogue",
        "docs": "https://docs.smartify.in/docs/for-installers/specs-reference",
        "notes": [
            "Plan loads at recommended_load, not max_switching.",
            "Never assume a value named in to_be_confirmed; ask Smartify support.",
            "Counting rules for estimates: https://docs.smartify.in/docs/for-installers/estimation-rules",
        ],
        "products": [product(p) for p in sorted(products, key=lambda p: p["SKU"])],
    }


if __name__ == "__main__":
    if len(sys.argv) != 3 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[2]):
        sys.exit(__doc__)
    data = build(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), sys.argv[2])
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(data['products'])} products to {OUT.name}")
