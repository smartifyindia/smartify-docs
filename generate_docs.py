#!/usr/bin/env python3
"""
Generate MDX documentation from products.json for the Smartify Fumadocs site.
Run: python3 generate_docs.py
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from collections import Counter

# ── Paths ──────────────────────────────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).parent
# SMARTIFY_CATALOG_DIR points the generator at another checkout of the catalog
# repo (e.g. a git worktree) without editing this file.
CATALOG_DIR = Path(os.environ.get("SMARTIFY_CATALOG_DIR", "/Users/abhi/Github/Smartify/smartify-product-catalog"))
PRODUCTS_JSON = CATALOG_DIR / "products.json"
IMAGES_SRC = CATALOG_DIR / "images"
DOCS_DIR = SCRIPT_DIR / "content" / "docs"
CONTENT_DIR = DOCS_DIR / "products"
PUBLIC_IMAGES = SCRIPT_DIR / "public" / "images"
PUBLISHED_SPECS = SCRIPT_DIR / "public" / "smartify-specs.json"  # box and cut-out sizes

# ── Category mapping ───────────────────────────────────────────────────────────
# Maps products.json category[0] → folder slug, display name, description, icon
CATEGORY_MAP = {
    "Smart Switches": {
        "slug": "switches",
        "title": "TAC Smart Switches",
        "description": "Zigbee smart switches for in-wall installation — TAC series.",
        "icon": "ToggleLeft",
        "order": 3,
    },
    "Smart Panels": {
        "slug": "panels",
        "title": "Smart Panels",
        "description": "TOQ capacitive touch panels and large-format control panels.",
        "icon": "LayoutGrid",
        "order": 4,
    },
    "Retrofit Switches": {
        "slug": "retrofit",
        "title": "Retrofit Relays & Dimmers",
        "description": "Zigbee modules that retrofit behind existing switches — no new hardware required.",
        "icon": "Wrench",
        "order": 5,
    },
    "Retrofit Dimmers": {
        "slug": "retrofit",
        "title": "Retrofit Relays & Dimmers",
        "description": "Zigbee modules that retrofit behind existing switches — no new hardware required.",
        "icon": "Wrench",
        "order": 5,
    },
    "Curtain & Shutter Control": {
        "slug": "retrofit",
        "title": "Retrofit Relays & Dimmers",
        "description": "Zigbee modules that retrofit behind existing switches — no new hardware required.",
        "icon": "Wrench",
        "order": 5,
    },
    "Sensors": {
        "slug": "sensors",
        "title": "Sensors",
        "description": "Zigbee sensors for occupancy, motion, contact, vibration, and presence detection.",
        "icon": "Activity",
        "order": 6,
    },
    "Gateways": {
        "slug": "gateways",
        "title": "Gateways & Hubs",
        "description": "Zigbee coordinators and protocol bridges — the brain of your Smartify setup.",
        "icon": "Network",
        "order": 7,
    },
    "IR Controllers": {
        "slug": "ir-blasters",
        "title": "IR Blasters",
        "description": "WiFi IR blasters to control ACs, TVs, and IR-based appliances.",
        "icon": "Wifi",
        "order": 8,
    },
    "IR & RF Controllers": {
        "slug": "ir-blasters",
        "title": "IR Blasters",
        "description": "WiFi IR blasters to control ACs, TVs, and IR-based appliances.",
        "icon": "Wifi",
        "order": 8,
    },
    "Smart Lighting": {
        "slug": "led-controllers",
        "title": "LED Controllers",
        "description": "Zigbee LED controllers for CV RGB+CCT and CCT strip lighting.",
        "icon": "Lightbulb",
        "order": 9,
    },
    "Scene Controllers": {
        "slug": "switches",
        "title": "TAC Smart Switches",
        "description": "Zigbee smart switches for in-wall installation — TAC series.",
        "icon": "ToggleLeft",
        "order": 3,
    },
    "Smart Sockets": {
        "slug": "switches",
        "title": "TAC Smart Switches",
        "description": "Zigbee smart switches for in-wall installation — TAC series.",
        "icon": "ToggleLeft",
        "order": 3,
    },
}

# Product range (first word of the name) → heading anchor on the specifications reference.
RANGE_SPECS = {
    "TAC": "tac-tactile-switches",
    "TOQ": "toq-touch-panels",
    "Layer": "layer-retrofit-modules",
    "Core": "core-gateways",
    "Convergia": "core-gateways",
    "Lume": "lume-led-controllers",
    "Aware": "aware-sensors",
    "Reach": "reach-ir-and-rf-blasters",
    "Interface": "interface-screens-and-scene-switches",
}

# Categories that connect to mains wiring and so need the wiring reference.
WIRED_CATEGORIES = {"switches", "panels", "retrofit", "led-controllers"}

# Product whose photo stands for its category on the landing page.
CATEGORY_COVER = {
    "switches": "TAC 4",
    "panels": "TOQ 8T+1F",
    "retrofit": "Layer Relay 2",
    "sensors": "Aware Motion",
    "gateways": "Core Matter",
    "ir-blasters": "Reach IR Pro",
    "led-controllers": "Lume CV RGB+",
}

# Products covered by one section of a category guide that spans several devices.
PRODUCT_GUIDE_SECTION = {
    "Aware Motion": "Motion Sensor",
    "Aware Wave": "mmWave Presence Sensor (USB & Ceiling)",
    "Aware Wave Pro": "mmWave Presence Sensor (USB & Ceiling)",
    "Aware Contact": "Contact Sensor",
    "Aware Vibration": "Vibration Sensor",
    "Core LAN": "Wired Gateway",
    "Core VRV": "VRV Gateway",
    "Core DALI": "DALI Gateway",
}

# ── Installation guides per category ──────────────────────────────────────────
INSTALL_GUIDES = {
    "switches": """
## Installation

### Requirements
- Standard 2-module or 4-module flush box
- Live, Neutral, and Load wires available at the switch location
- Zigbee coordinator (gateway) within range

### Steps
1. **Turn off the circuit breaker** for the circuit you're working on.
2. Remove the existing switch plate and pull out the wires.
3. Connect **Live (L)** → L terminal, **Neutral (N)** → N terminal, **Load** → the load terminal(s).
4. Tuck the module into the flush box and fit the TAC switch plate.
5. Restore power. The LED indicator will blink — the device is ready to pair.
6. Open your Zigbee coordinator app (Home Assistant, SmartThings, etc.) and put it in pairing mode.
7. Press and hold the switch for 5 seconds until the LED blinks rapidly — pairing begins.

### Wiring Notes
- Neutral wire is **required** for all TAC switches.
- Maximum load per channel: see product specifications.
- For ceiling fans, use the TAC F (fan speed controller variant).
""",
    "panels": """
## Installation

### Requirements
- Standard flush box compatible with panel dimensions
- Live, Neutral, Load wires
- Zigbee coordinator within range

### Steps
1. Switch off the circuit breaker.
2. Mount the backplate/box to the wall.
3. Connect wiring per the channel labels on the panel.
4. Snap or screw the panel into position.
5. Restore power and pair with your Zigbee coordinator.
6. Configure scenes and buttons in the Smartify or Home Assistant UI.

### Notes
- Touch panels must be grounded to avoid false triggers.
- Ensure the panel is flush against the wall for reliable capacitive touch detection.
""",
    "retrofit": """
## Installation

### Requirements
- Existing wall switch in a flush box (≥ 60mm depth recommended)
- Live, Neutral, and Load wires in the flush box
- Zigbee coordinator within range

### Steps
1. **Turn off the circuit breaker** for the affected circuit.
2. Remove the existing switch plate. The retrofit module sits *behind* the existing switch — no visible hardware change.
3. Connect wiring:
   - **Live** → L input
   - **Neutral** → N input
   - **Load** → load output(s)
4. Fit the module into the flush box. Use DIN rail adapters for panel board installation.
5. Replace the switch plate.
6. Restore power. The device will blink — ready to pair.
7. Pair with your Zigbee coordinator.

### Load Limits
- Standard relay: up to 4A direct. For 4–10A, use an external relay/SSR/contactor.
- 40A relay: rated for direct high-current switching. Proper cable sizing and circuit protection mandatory.
- Dimmer modules: resistive and leading-edge dimmable loads only. Not suitable for ceiling fans.

### Shutter Module
The shutter module controls motorised curtains, blinds, and shutters:
- **M1, M2** → motor up/down terminals
- Configure travel time in your coordinator for accurate position reporting.
""",
    "sensors": """
## Placement & Setup

### Motion Sensor
- Mount at 2–2.5m height, angled downward for best coverage.
- Avoid direct sunlight, HVAC vents, and heat sources to prevent false triggers.
- Detection angle: ~110°, range: ~7m.

### mmWave Presence Sensor (USB & Ceiling)
- Designed for **continuous presence detection** — detects stationary occupants unlike PIR sensors.
- Ceiling mount: Install in the centre of the room, directly above the target zone.
- USB variant: Connect to a USB-A power adapter; position near the area to monitor.
- Configure sensitivity and detection zones in Home Assistant.

### Contact Sensor
- Attach the main sensor to the door/window frame and the magnet to the moving panel.
- Align within 10mm for reliable open/close detection.
- Battery-powered; typical life 1–2 years.

### Vibration Sensor
- Attach to surfaces you want to monitor (doors, windows, appliances).
- Sensitive to physical shock and movement.
- Tune sensitivity via coordinator to avoid false alarms from nearby vibrations.
""",
    "gateways": """
## Setup

### Wired Gateway
1. Connect via Ethernet to your router or switch.
2. Power via USB-C.
3. Add the gateway in Home Assistant (Zigbee integration → EZSP or Zigbee2MQTT).
4. Begin pairing Zigbee devices.

### Matter Gateway (Convergia)
1. Connect via Ethernet.
2. Add to Apple Home, Google Home, or SmartThings using the Matter QR code on the device.
3. All Zigbee child devices appear automatically in the Matter fabric.

### VRV Gateway
Bridges Zigbee to VRV/VRF air conditioning systems (Daikin, Mitsubishi, etc.).
- Wire the gateway's X, Y terminals to the VRF communication port (X, Y) of the VRV/VRF system.
- Power the gateway from its external adapter. Do not connect 220V directly.
- Confirm your VRV/VRF system is compatible before installation.

### DALI Gateway
Bridges Zigbee to DALI-2 lighting systems.
- Connect DALI bus terminals to the DALI line.
- Each gateway supports up to 64 DALI addresses.
- Configure via Home Assistant DALI integration.
""",
    "ir-blasters": """
## Setup

### Network
- Connect to 2.4GHz WiFi (5GHz not supported).
- Use the Smartify or Tuya Smart app for initial pairing.

### Adding Devices
1. In the app, select the IR blaster.
2. Add a new device → choose the appliance type (AC, TV, Fan, etc.).
3. Point the IR blaster at the appliance and follow the learning/preset instructions.

### AC Control (with Temp/Humidity Sensor)
The IR Blaster w/ Analog Screen includes a built-in temperature and humidity display:
- Use automations to trigger AC on/off based on room temperature.
- Integrates with Home Assistant via local Tuya or cloud Tuya integration.

### Placement
- Place in line-of-sight of target devices.
- Range: up to 8m in open space.
- Avoid placing behind glass or thick obstacles.
""",
    "led-controllers": """
## Wiring

### CV RGB+CCT Controller
- **R, G, B** → respective colour channels of your LED strip
- **WW, CW** → warm white and cool white channels
- **12V / 24V** → match your strip's voltage
- Maximum load: check product specifications per channel

### CV CCT Controller
- **WW, CW** → warm and cool white channels
- Enables smooth colour temperature tuning from warm to cool white

### Setup
1. Wire the controller per the diagram above.
2. Connect to power.
3. Pair with your Zigbee coordinator.
4. In Home Assistant, the light entity will expose colour temperature and brightness controls.

### Tips
- Use a power supply rated at ≥1.2× the total LED strip wattage.
- Run separate power supplies for runs longer than 5m to avoid voltage drop.
""",
}

# Electrical models differ in terminals, neutral requirements and load limits.
# Do not apply one model's wiring diagram or ratings to an entire category.
for electrical_category in ("switches", "panels", "retrofit", "led-controllers"):
    INSTALL_GUIDES[electrical_category] = """
## Installation and wiring

Installation must be performed by a qualified electrician. Isolate the circuit
and verify it is de-energized before working on it. Use the device-specific wiring diagram
supplied with the exact model, and check its published specifications and load limits.
Neutral requirements, terminal labels, supported loads and mounting vary by model.
Contact Smartify support if the diagram or product specifications are unavailable or unclear.
"""

# ── Category-level installation page descriptions ─────────────────────────────
CATEGORY_OVERVIEW = {
    "switches": (
        "In-wall Zigbee smart switches in the TAC series. "
        "Single, double, triple, quad, heavy-load, scene switch, and curtain variants. "
        "The series also includes the TAC F, a wall fan regulator that is not smart. "
        "Compatible with standard Indian flush boxes."
    ),
    "panels": (
        "Capacitive touch control panels in the TOQ series and large 4\"/10\" Android panels. "
        "Multi-touch, scene control, fan and socket combinations."
    ),
    "retrofit": (
        "Zigbee relay and dimmer modules that fit behind your existing switches — "
        "no visible hardware change. Also includes the Zigbee shutter module for motorised blinds."
    ),
    "sensors": (
        "Zigbee sensors for automating your home: motion, contact, vibration, and cutting-edge "
        "mmWave presence sensors that detect stationary occupants."
    ),
    "gateways": (
        "Zigbee coordinators and protocol bridges. Wired Ethernet, Matter-compatible, VRV, and DALI variants "
        "to integrate any Smartify device with any smart home platform."
    ),
    "ir-blasters": (
        "WiFi IR blasters to bring legacy appliances — ACs, TVs, fans — into your smart home "
        "without hardware replacement."
    ),
    "led-controllers": (
        "Zigbee LED controllers for CV RGB+CCT and CCT LED strips. "
        "Full colour and tunable white control via Home Assistant."
    ),
}


def slugify(name: str) -> str:
    """Convert product name to URL-safe slug."""
    s = name.lower()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_]+", "-", s)
    s = re.sub(r"-+", "-", s)
    return s.strip("-")


def inr(amount: int) -> str:
    """Format INR with Indian number system."""
    s = str(int(amount))
    if len(s) <= 3:
        return f"₹{s}"
    # Insert commas for Indian format
    last3 = s[-3:]
    rest = s[:-3]
    parts = []
    while len(rest) > 2:
        parts.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.append(rest)
    parts.reverse()
    return "₹" + ",".join(parts) + "," + last3


def image_path_for(product: dict) -> str | None:
    """Return the public path to the product's hero image (URL-encoded)."""
    from urllib.parse import quote
    hero = product.get("images", {}).get("hero", "")
    if not hero:
        return None
    filename = Path(hero).name
    return f"/images/{quote(filename)}"


def specs_table(specs: dict, extra: list[tuple[str, str]] = ()) -> str:
    """Render specs, then any extra (label, value) rows, as an MDX table."""
    rows = []
    field_labels = {
        "channels": "Channels",
        "max_switching_capacity": "Max Switching",
        "recommended_load": "Recommended Load",
        "installation": "Installation",
        "compatibility": "Compatibility",
    }
    # Add summary if present
    summary = specs.get("summary", "")

    for key, label in field_labels.items():
        val = specs.get(key, "")
        if val:
            rows.append(f"| {label} | {mdx_safe(val)} |")

    # Parse summary for additional specs
    if summary:
        for part in summary.split("|"):
            part = part.strip()
            if ":" in part:
                k, v = part.split(":", 1)
                label = mdx_safe(k.strip())
                val = mdx_safe(v.strip())
                # Avoid duplicates
                if not any(label.lower() in r.lower() for r in rows):
                    rows.append(f"| {label} | {val} |")

    rows += [f"| {label} | {mdx_safe(value)} |" for label, value in extra]

    if not rows:
        return ""

    return "| Specification | Value |\n|---|---|\n" + "\n".join(rows)


def assistants_badges(assistants: list[str]) -> str:
    if not assistants:
        return ""
    # Collapse lines and neutralise delimiters before wrapping catalog text.
    labels = [" ".join(mdx_text(a).split()).replace("`", "&#96;") for a in assistants]
    badges = " · ".join(f"`{label}`" for label in labels)
    return f"\n**Works with:** {badges}\n"


def yaml_str(s: str) -> str:
    """Return a YAML-safe quoted string (double-quoted, internal quotes escaped).

    Newlines and other control characters are escaped too, so a value can never
    close the frontmatter block or add keys to it.
    """
    escaped = (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )
    escaped = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", escaped)
    return f'"{escaped}"'


_MDX_ENTITIES = {"{": "&#123;", "}": "&#125;", "<": "&lt;", ">": "&gt;"}
_ESM_LINE = re.compile(r"(?m)^([ \t]*)(import|export)\b")


def mdx_text(s) -> str:
    """Escape catalog text for MDX body, JSX-children and attribute context.

    MDX compiles `{expr}`, `<Tag>` and line-leading `import`/`export` to code, so
    catalog strings must never reach the page source raw. Markdown punctuation is
    left alone; only the four code-significant characters and ESM line starts are
    neutralised with HTML entities.
    """
    if s is None:
        return ""
    if not isinstance(s, str):
        raise TypeError(f"expected a string catalog field, got {type(s).__name__}")
    s = "".join(_MDX_ENTITIES.get(ch, ch) for ch in s)
    return _ESM_LINE.sub(lambda m: f"{m.group(1)}&#{ord(m.group(2)[0])};{m.group(2)[1:]}", s)


def mdx_safe(s) -> str:
    """Escape catalog text for an MDX table cell (also keeps `|` from splitting it)."""
    return mdx_text(s).replace("|", "&#124;")


def mdx_line(s) -> str:
    """Escape catalog text for a single-line list item."""
    return " ".join(mdx_text(s).split())


def mdx_attr(s) -> str:
    """Escape catalog text for a double-quoted JSX attribute."""
    return mdx_line(s).replace('"', "&quot;")


def mdx_alt(s) -> str:
    """Escape catalog text for markdown image alt text."""
    s = " ".join(mdx_text(s).split())
    return s.replace("[", "&#91;").replace("]", "&#93;")


_SLUG_RE = re.compile(r"[a-z0-9][a-z0-9-]*")  # no separators, dots or leading hyphen


def product_slug(p: dict) -> str:
    """Return the page slug for a product, rejecting anything that is not a bare slug.

    A catalog-supplied slug becomes a file name and a URL path segment, so it must
    not contain path separators or `..`. `index` is reserved for the category page.
    """
    slug = p.get("slug") or slugify(p["name"])
    if not isinstance(slug, str) or not _SLUG_RE.fullmatch(slug) or slug == "index":
        raise ValueError(f"unsafe product slug {slug!r} for {p.get('name')!r}: use lowercase letters, digits and hyphens")
    return slug


def strip_embedded_specs(text: str) -> str:
    """Strip 'Key Specifications' bullet list and inline warnings from technical description.

    The technical description in products.json embeds a spec list and ⚠ warnings
    that duplicate the structured Specifications table. This strips everything from
    the first 'Key Specifications' heading or '⚠' line onward.
    """
    for marker in ["\nKey Specifications", "\n⚠"]:
        idx = text.find(marker)
        if idx != -1:
            text = text[:idx]
    return text.strip()


def natural_key(p: dict) -> list:
    """Sort key that puts TOQ 4T before TOQ 10T."""
    return [(0, int(part)) if part.isdigit() else (1, part)
            for part in re.split(r"(\d+)", p["name"].lower()) if part]


def sort_products(products: list[dict]) -> list[dict]:
    """Order a category for browsing: its largest range first, then by name."""
    sizes = Counter(p["name"].split()[0] for p in products)
    return sorted(products, key=lambda p: (-sizes[p["name"].split()[0]], natural_key(p)))


def published_mounting_rows(name: str) -> list[tuple[str, str]]:
    """Wall box and cut-out sizes from the published specs file, for panels that have them."""
    specs = {x["name"]: x for x in json.loads(PUBLISHED_SPECS.read_text())["products"]}.get(name, {})
    if not specs.get("furniture_cutout_mm"):
        return []

    def size(value: str) -> str:
        return value.replace(" x ", " × ") + " mm"

    rows = [
        ("GI box", specs.get("gi_box")),
        ("Glass plate (W × H)", size(specs["plate_size_mm"]) if specs.get("plate_size_mm") else None),
        ("Furniture cut-out (W × H)", size(specs["furniture_cutout_mm"])),
        ("Depth behind wall", f"{specs['depth_behind_wall_mm']} mm" if specs.get("depth_behind_wall_mm") else None),
    ]
    return [(label, value) for label, value in rows if value]


def range_specs_link(name: str) -> str | None:
    """Section of the specifications reference that lists this product's range."""
    anchor = RANGE_SPECS.get(name.split()[0])
    return f"/docs/for-installers/specs-reference#{anchor}" if anchor else None


def pairing_link(p: dict, category_slug: str) -> str | None:
    """Link to the published pairing procedure, or None when the device does not pair over Zigbee/Wi-Fi.

    Points at a section only when that section covers the product; other Zigbee devices
    get the page itself, which carries the general rules.
    """
    page = "/docs/for-installers/pairing-and-reset"
    name = p["name"]
    protocol = p.get("protocol") or ""
    if category_slug == "gateways" or not protocol.startswith(("Zigbee", "Wi-Fi 2.4")):
        return None
    if name in {"TAC 1", "TAC 2", "TAC 3", "TAC 4", "TAC 6", "TAC 6+", "TAC HL", "TAC SH"}:
        return f"{page}#tac-switches"
    if name.startswith(("Layer Relay", "Layer Dimmer")):
        return f"{page}#retrofit-modules"
    for prefix, anchor in (("TOQ ", "toq-panels"), ("Reach ", "ir-blasters"), ("Aware Wave", "mmwave-sensors"), ("Aware ", "sensors")):
        if name.startswith(prefix):
            return f"{page}#{anchor}"
    return page


def installer_links(p: dict, category_slug: str) -> str:
    """Links from a product to the installer pages that cover it."""
    name = p["name"]
    links = [("Pairing and reset", pairing_link(p, category_slug))]
    if category_slug in WIRED_CATEGORIES:
        links.append(("Wiring reference", "/docs/for-installers/wiring-reference"))
    if category_slug == "gateways":
        links.append(("Choose a gateway", "/docs/for-installers/gateway-selection"))
    links.append(("Compare the range", range_specs_link(name)))
    return " ".join(f"[{label}]({href})" for label, href in links if href)


def install_guide_for(name: str, category_slug: str) -> str:
    """Category guide, cut down to the one section for this product where that is unambiguous."""
    guide = INSTALL_GUIDES.get(category_slug, "")
    section = PRODUCT_GUIDE_SECTION.get(name)
    if not section:
        return guide
    head, *sections = re.split(r"(?m)^(?=### )", guide)
    match = [text for text in sections if text.startswith(f"### {section}\n")]
    if len(match) != 1:
        raise ValueError(f"no install section {section!r} in the {category_slug} guide")
    return head + match[0]


def product_page(p: dict, category_slug: str) -> str:
    """Generate MDX content for a single product page."""
    name = p["name"]
    desc_technical = p.get("description", {}).get("technical", "") or ""
    if not isinstance(desc_technical, str):
        raise TypeError(f"{name!r}: description.technical must be a string")
    specs = p.get("specs", {})
    pricing = p.get("pricing", {})
    limitations = p.get("limitations", "")
    dependencies = p.get("dependencies", "")
    assistants = p.get("assistants", [])
    protocol = p.get("protocol", "")
    device_type = p.get("device_type", "")
    img = image_path_for(p)

    # Frontmatter — use first line of technical description (not marketing tagline)
    tech_prose = strip_embedded_specs(desc_technical)
    tech_first_line = (
        tech_prose.splitlines()[0]
        if tech_prose
        else f"{name} — Smartify smart home product"
    )
    frontmatter = f"""---
title: {yaml_str(name)}
description: {yaml_str(tech_first_line)}
---
"""

    # Hero image
    hero = f"\n![{mdx_alt(name)}]({img})\n" if img else ""

    # Key facts
    facts = []
    if device_type:
        facts.append(f"- **Type:** {mdx_line(device_type)}")
    if protocol:
        facts.append(f"- **Protocol:** {mdx_line(protocol)}")
    if pricing.get("srp_inr"):
        facts.append(f"- **SRP:** {inr(pricing['srp_inr'])} (incl. GST)")
    facts_block = "\n" + "\n".join(facts) + "\n" if facts else ""

    # Works with badges
    assistants_str = assistants_badges(assistants)

    header = (
        "\n<ProductHeader>\n"
        + hero
        + facts_block
        + assistants_str
        + f"\n{installer_links(p, category_slug)}\n"
        + "\n</ProductHeader>\n"
    )

    # Callouts — moved to top, before any section headings
    callouts = []
    if limitations:
        callouts.append(f'<Callout type="warn">{mdx_text(limitations)}</Callout>')
    if dependencies:
        callouts.append(f'<Callout type="info">Requires: {mdx_text(dependencies)}</Callout>')
    callouts_section = ("\n" + "\n\n".join(callouts) + "\n") if callouts else ""

    # Description — the first line is already on the page as its description
    more_prose = tech_prose.partition("\n")[2].strip()
    desc_section = f"\n## Description\n\n{mdx_text(more_prose)}\n" if more_prose else ""

    # Specifications table
    specs_str = specs_table(specs, published_mounting_rows(name))
    specs_section = f"\n## Specifications\n\n{specs_str}\n" if specs_str else ""

    # Installation — category guide on every product page (self-contained for installers)
    install_guide = install_guide_for(name, category_slug)
    install_section = f"\n{install_guide}\n" if install_guide else ""

    # Ordering (renamed from Pricing)
    pricing_rows = []
    if pricing.get("srp_inr"):
        pricing_rows.append(f"| SRP (incl. GST) | {inr(pricing['srp_inr'])} |")
    if pricing.get("gst_rate"):
        pricing_rows.append(f"| GST Rate | {mdx_safe(str(pricing['gst_rate']))}% |")
    if pricing.get("hsn"):
        pricing_rows.append(f"| HSN Code | {mdx_safe(str(pricing['hsn']))} |")
    ordering_section = (
        "\n## Ordering\n\n| Detail | Value |\n|---|---|\n" + "\n".join(pricing_rows) + "\n"
        if pricing_rows
        else ""
    )

    return (
        frontmatter
        + header
        + callouts_section
        + specs_section
        + desc_section
        + install_section
        + ordering_section
    )


def category_index(slug: str, title: str, products: list[dict]) -> str:
    """Generate MDX for a category index page."""
    overview = CATEGORY_OVERVIEW.get(slug, f"{title} products from Smartify.")
    install_guide = INSTALL_GUIDES.get(slug, "")

    cards = []
    for p in products:
        srp = p.get("pricing", {}).get("srp_inr")
        summary = [mdx_line(p.get("device_type")), f"SRP {inr(srp)} incl. GST" if srp else ""]
        cards.append(product_card(
            f"/docs/products/{slug}/{product_slug(p)}", p["name"], image_path_for(p),
            "\n\n".join(part for part in summary if part),
        ))

    links = []
    for anchor in dict.fromkeys(filter(None, (range_specs_link(p["name"]) for p in products))):
        range_name = next(p["name"].split()[0] for p in products if range_specs_link(p["name"]) == anchor)
        links.append(f"- [{range_name} specifications in one table]({anchor})")
    if slug == "gateways":
        links.append("- [Which gateway to choose](/docs/for-installers/gateway-selection)")
    if any(pairing_link(p, slug) for p in products):
        links.append("- [Pairing and factory reset](/docs/for-installers/pairing-and-reset)")
    if slug in WIRED_CATEGORIES:
        links.append("- [Wiring reference](/docs/for-installers/wiring-reference)")
    links_block = "\n".join(links)

    return f"""---
title: {yaml_str(title)}
description: {yaml_str(overview)}
---

## Products in this category

{card_grid(cards)}

## Installer references

{links_block}

{install_guide}
"""


def card_grid(cards: list[str]) -> str:
    return "<ProductCards>\n" + "\n".join(cards) + "\n</ProductCards>"


def product_card(href: str, title: str, image: str | None, body: str) -> str:
    """One photo card. `body` must already be escaped."""
    # The web server only finds file names with literal brackets, not %28 and %29.
    src = image.replace("%28", "(").replace("%29", ")") if image else ""
    image_attr = f' image="{mdx_attr(src)}"' if src else ""
    return f'<ProductCard href="{href}" title="{mdx_attr(title)}"{image_attr}>\n\n{body}\n\n</ProductCard>'


def top_level_index(by_category: dict) -> str:
    """Generate the top-level docs/index.mdx welcome page."""
    cards = []
    for slug, data in sorted(by_category.items(), key=lambda x: x[1]["order"]):
        products = data["products"]
        cover = next((p for p in products if p["name"] == CATEGORY_COVER.get(slug)), products[0] if products else None)
        cards.append(product_card(
            f"/docs/products/{slug}", data["title"], image_path_for(cover) if cover else None,
            f"{len(products)} products",
        ))
    cards_block = card_grid(cards)

    return f"""---
title: "Intro"
description: "Technical documentation for Smartify — specs, wiring guides, and integration references for every product in the catalog."
---

<DocsSearch />

## Products

{cards_block}

## Installing or fixing something

- [Pair or factory reset a device](/docs/for-installers/pairing-and-reset)
- [Compare load ratings, box sizes and cut-outs](/docs/for-installers/specs-reference)
- [Wire a switch, relay, dimmer or shutter](/docs/for-installers/wiring-reference)
- [Choose a gateway](/docs/for-installers/gateway-selection)
- [Answers to common site questions](/docs/for-installers/technical-answers)
- [Set up Home Assistant](/docs/for-installers/home-assistant-config)

## New to Smartify

Smartify is a Zigbee 3.0 smart home platform built for Indian homes.

- [Getting started](/docs/products/getting-started): gateway setup, Home Assistant install, first device pairing
- [Why Smartify](/docs/products/why-smartify): how Zigbee compares to WiFi switches, platform independence, Indian market fit
- [Support](/docs/products/support): troubleshooting and contact information
- [Warranty](/docs/products/warranty): 5-year warranty terms and how to make a claim

## Compatible Platforms

Smartify smart devices connect over **Zigbee 3.0** unless their product page lists another protocol. The TAC F fan regulator is not smart and does not connect to a platform. Supported platforms:

- **Home Assistant** — local control, no cloud required (recommended)
- **Apple HomeKit** — via Matter-compatible gateway
- **Amazon Alexa** — via gateway
- **Google Home** — via gateway
"""


def getting_started() -> str:
    return """---
title: "Getting Started"
description: "Introduction to the Smartify ecosystem — what you need to get started with smart home automation."
---

## What you need

| Component | Description |
|---|---|
| **Zigbee Gateway** | The coordinator that all devices connect to. Required for every installation. |
| **Switches / Panels / Sensors** | The devices you want to automate. Mix and match from the catalog. |
| **Smart Home Platform** | Home Assistant (recommended), or Apple HomeKit / Google Home / Alexa via the gateway. |
| **Internet connection** | Only needed for cloud integrations. Home Assistant runs fully local. |

## Setup

<Steps>
<Step>
### Choose a gateway
The [Core LAN](../gateways/zigbee-gateway-wired) is the most versatile option.
For Matter-native setups, use the [Convergia](../gateways/convergia).
</Step>
<Step>
### Install Home Assistant
Run on a Raspberry Pi, NUC, or VM. [Home Assistant installation →](https://www.home-assistant.io/installation/)
</Step>
<Step>
### Add the Zigbee integration
In Home Assistant: **Settings → Devices &amp; Services → Add Integration → Zigbee Home Automation (ZHA)** or Zigbee2MQTT.
</Step>
<Step>
### Pair your devices
Power on each device. Follow the pairing instructions on its product page.
</Step>
<Step>
### Build automations
Use Home Assistant's automation editor to trigger devices by time, sensor state, or scene.
</Step>
</Steps>

## Zigbee Network Notes

- All Zigbee devices create a **mesh network** — the more mains-powered devices, the stronger the mesh.
- Sensors and battery-powered devices are end devices and do not extend the mesh.
- Gateways require **2.4GHz WiFi or Ethernet**. 5GHz is not supported.

## Resources

- [Smartify website →](https://smartify.in)
- [Home Assistant community forums →](https://community.home-assistant.io/)
"""


def why_smartify() -> str:
    return """---
title: "Why Smartify"
description: "How Smartify compares to typical WiFi smart home products — protocol, reliability, and ecosystem."
---

## Zigbee vs WiFi

| | Smartify (Zigbee 3.0) | Typical WiFi switches |
|---|---|---|
| **Protocol** | Zigbee 3.0 mesh | WiFi (2.4GHz) |
| **Cloud dependency** | None — works fully local via Home Assistant | Requires vendor cloud; breaks if cloud goes down |
| **Mesh range** | Self-healing mesh — every mains device extends coverage | Point-to-point — dead zones common in large homes |
| **Network load** | Separate Zigbee radio — zero WiFi congestion | Adds every device to your WiFi router |
| **Interoperability** | Open standard — works with Home Assistant, HomeKit, Alexa, Google | Locked to vendor app; cross-brand automations unreliable |
| **Wiring** | Installation and neutral requirements depend on the exact model | Varies by brand and model |
| **Retrofit** | Relay and dimmer modules fit behind existing switches | Limited retrofit options |
| **Longevity** | Zigbee 3.0 is a decade-old open standard with broad support | Vendor may discontinue app or cloud service |

## Platform independence

Smartify devices are not tied to any vendor cloud or app. Because they use the open Zigbee 3.0 standard, you can control them with:

- **Home Assistant** — fully local, no subscription, unlimited automations
- **Apple HomeKit** — via Matter-compatible Convergia gateway
- **Amazon Alexa / Google Home** — via gateway

If a platform stops supporting a feature, you can switch to another without replacing hardware.

## Built for Indian homes

- All switches fit **standard 3-module and 4-module flush boxes** used across India — no custom boxes or special backboxes
- Neutral requirements vary by model and installation; consult the device-specific wiring diagram and Smartify support
- Retrofit relays and dimmers fit **behind existing switches** — no visible hardware change
- Tested for **230V / 50Hz** mains with Indian load profiles (fans, geysers, AC units)
"""


def support_page() -> str:
    return """---
title: "Support"
description: "Get help with Smartify products — technical support, troubleshooting, and contact information."
---

## Contact Support

- **Email:** support@smartify.in
- **Website:** [smartify.in/contact](https://smartify.in/contact)
- **WhatsApp:** Available via the website

## Troubleshooting

Before contacting support, check:

1. **Device not pairing** — ensure the gateway is in pairing mode and the device has been factory reset. See [Pairing & Reset](./for-installers/pairing-and-reset) for per-device procedures.
2. **Device offline** — check Zigbee mesh coverage. Mains-powered devices extend the mesh; battery devices do not.
3. **Gateway unreachable** — verify 2.4GHz WiFi or Ethernet connection. 5GHz is not supported.

## Community

- [Home Assistant community forums →](https://community.home-assistant.io/)
- [Home Assistant Zigbee docs →](https://www.home-assistant.io/integrations/zha/)
"""


def warranty_page() -> str:
    return """---
title: "Warranty"
description: "Smartify product warranty terms and how to make a warranty claim."
---

## Coverage

All Smartify products carry a **5-year warranty** from the date of purchase against manufacturing defects.

**Covered:**
- Hardware failure under normal operating conditions
- Factory defects in materials or workmanship

**Not covered:**
- Physical damage, water ingress, or incorrect installation
- Damage from voltage surges or wiring faults
- Products modified outside Smartify-authorised channels

## Making a Claim

1. Email **support@smartify.in** with your order number and a description of the issue
2. Attach proof of purchase — invoice or order confirmation
3. Smartify support will confirm eligibility and arrange replacement or repair

## Contact

- **Email:** support@smartify.in
- **Website:** [smartify.in/contact](https://smartify.in/contact)
"""


def for_installers_index() -> str:
    return """---
title: "For Installers"
description: "Technical reference for Smartify installation professionals — gateway selection, wiring, pairing, Home Assistant config, and dealer onboarding."
---

Technical reference for installation professionals. Use [**pro.smartify.in**](https://pro.smartify.in) to create estimates, manage leads, and access dealer pricing.

<Cards>
  <Card href="./gateway-selection" title="Gateway Selection">
    Which Smartify gateway to specify for each installation type — standard, HomeKit, HVAC, commercial DALI, and on-premise.
  </Card>
  <Card href="./wiring-reference" title="Wiring Reference">
    Load ratings, wiring diagrams, and compatibility notes for switches, retrofit relays, dimmers, and shutter modules.
  </Card>
  <Card href="./pairing-and-reset" title="Pairing &amp; Reset">
    Zigbee pairing modes and factory reset procedures for every Smartify device category.
  </Card>
  <Card href="./home-assistant-config" title="Home Assistant Config">
    ZHA and Zigbee2MQTT configuration, channel selection, and automation examples.
  </Card>
  <Card href="./estimate-workflow" title="Estimate Workflow">
    Step-by-step guide to creating a smart home estimate on pro.smartify.in — property details, device selection, and PDF generation.
  </Card>
  <Card href="./dealer-onboarding" title="Dealer Onboarding">
    Partnership tiers, onboarding steps, lead subscription model, and how to get started on pro.smartify.in.
  </Card>
</Cards>
"""


def for_installers_pairing() -> str:
    return """---
title: "Pairing & Reset"
description: "Zigbee pairing modes and factory reset procedures for Smartify devices."
---

Most Smartify devices enter pairing mode when **powered on for the first time** or immediately after a factory reset. The gateway must be in pairing/permit-join mode before powering on the device.

## TAC Smart Switches

| Action | Procedure |
|---|---|
| **Pair** | Power on — enters pairing mode automatically if not previously paired |
| **Factory reset** | Press and hold the top button for **10 seconds** until the LED flashes rapidly |

## TOQ Touch Panels

| Action | Procedure |
|---|---|
| **Pair** | Power on — enters pairing mode automatically if not previously paired |
| **Factory reset** | Press and hold the reset pinhole for **5 seconds** |

## Retrofit Relays & Dimmers

| Action | Procedure |
|---|---|
| **Pair** | Power on — enters pairing mode automatically if not previously paired |
| **Factory reset** | Press the reset button **5 times rapidly** within 3 seconds |

## Sensors (Contact, Motion, Vibration)

| Action | Procedure |
|---|---|
| **Pair** | Insert battery — enters pairing mode automatically |
| **Factory reset** | Remove battery, hold reset button, reinsert battery while holding, release after 5 seconds |

## mmWave Sensors

| Action | Procedure |
|---|---|
| **Pair** | Power on — enters pairing mode automatically if not previously paired |
| **Factory reset** | Press and hold reset button for **10 seconds** |

## IR Blasters

| Action | Procedure |
|---|---|
| **Pair** | Power on — enters pairing mode automatically if not previously paired |
| **Factory reset** | Press reset button **3 times** within 2 seconds |

## Tips

- If a device does not appear in ZHA/Z2M within 60 seconds, factory reset and retry.
- Pair devices close to the gateway first, then move to final location.
- Pair mains-powered devices (switches, relays) before battery sensors — they extend the mesh.
"""


def for_installers_ha_config() -> str:
    return """---
title: "Home Assistant Config"
description: "YAML examples and ZHA / Zigbee2MQTT configuration for Smartify installations."
---

## ZHA (Zigbee Home Automation)

ZHA is built into Home Assistant — no additional software needed. Recommended for most installations.

**Enable:** Settings &rarr; Devices &amp; Services &rarr; Add Integration &rarr; Zigbee Home Automation

Select the gateway's serial port or IP address and click Submit.

### Channel selection

```yaml
# configuration.yaml
zha:
  zigpy_config:
    network:
      channel: 15   # avoid channels 1, 6, 11 which overlap common WiFi bands
```

### Automation example — motion-triggered light

```yaml
alias: "Motion — Living Room Light On"
trigger:
  - platform: state
    entity_id: binary_sensor.living_room_motion
    to: "on"
action:
  - service: light.turn_on
    target:
      entity_id: light.living_room_switch
```

## Zigbee2MQTT

Zigbee2MQTT exposes devices over MQTT and gives more control over device configuration.

Install via the **Zigbee2MQTT add-on** in Home Assistant. Minimal `configuration.yaml`:

```yaml
serial:
  port: /dev/ttyUSB0
advanced:
  network_key: GENERATE
  pan_id: GENERATE
frontend:
  enabled: true
```

### Permit join via MQTT

```bash
mosquitto_pub -t zigbee2mqtt/bridge/request/permit_join -m '{"value": true, "time": 60}'
```

## Useful automations

| Automation | Trigger | Action |
|---|---|---|
| Away mode | No motion for 10 min | Turn off all lights |
| Morning scene | Time 07:00 | Lights at 40% |
| AC control | Temp sensor &gt; 28°C | IR blaster: AC on 24°C |
| Night mode | Time 22:00 | Dim all lights to 10% |
"""


def for_installers_wiring() -> str:
    return """---
title: "Wiring Reference"
description: "How to find model-specific installation and electrical specifications."
---

## Before installation

Installation must be performed by a qualified electrician. Isolate the circuit
and verify it is de-energized before working on it. Use the device-specific wiring diagram
supplied with the exact model, and check the product specifications and load limits.

Neutral requirements, terminal labels, mounting, and compatible loads vary by model.
Do not assume that instructions for a retrofit module apply to a wall switch, or that
a shutter switch and a shutter module have the same motor connections or ratings.
For example, the catalog lists the Layer Shutter module at 2A; check its exact
specifications and the motor requirements before installation.

## Find the product

- [TAC switches](/docs/products/switches)
- [Panels](/docs/products/panels)
- [Retrofit relays, dimmers and shutter controls](/docs/products/retrofit)
- [LED controllers](/docs/products/led-controllers)

Contact Smartify support if the device-specific wiring diagram or product
specifications are unavailable or unclear.
"""


def for_installers_gateway_selection() -> str:
    return """---
title: "Gateway Selection"
description: "Which Smartify gateway to specify for each installation type — standard, HomeKit, HVAC, commercial DALI, and on-premise."
---

Every Smartify installation requires at least one gateway. Core LAN supports up to **300 Zigbee devices**, Core Matter up to **128**, and Core LAN (WiFi) up to **50**.

## Choosing the Right Gateway

| Scenario | Recommended Gateway |
|---|---|
| Standard home automation (Home Assistant / Alexa / Google) | Core LAN |
| Apple HomeKit integration | Core Matter |
| Large home (more devices than one gateway supports) | Multiple Core LAN |
| VRV / VRF HVAC control | Core VRV |
| KNX + Zigbee + local on-premise | Convergia |
| Commercial DALI lighting | Core DALI |

## Gateway Details

### Core LAN

The standard coordinator for most residential installations.

- Connects via **Ethernet**. The Core LAN (WiFi) model can also use **2.4GHz WiFi** (5GHz not supported)
- Supports **ZHA** (Zigbee Home Automation) and **Zigbee2MQTT**
- Capacity: 300 Zigbee devices (Core LAN (WiFi): 50)
- Integrates with Home Assistant, Amazon Alexa, Google Home

### Core Matter

Same as the Wired gateway plus Matter bridge — exposes Zigbee devices natively to **Apple HomeKit**, Google Home (Matter), and Amazon Alexa (Matter).

- Capacity: 128 devices
- Requires iOS 16+ / HomePod mini or Apple TV 4K as Matter controller
- All Zigbee devices appear as native HomeKit accessories

### Convergia

On-premise local gateway for premium installations.

- Runs locally — **no internet required for automation**
- Protocols: **Zigbee + KNX + WiFi + Matter**
- Use for: luxury residential, hospitality, offices with KNX infrastructure
- Includes local UI for configuration and scene management

### Core VRV

Bridges Zigbee to **VRV/VRF HVAC systems** (Daikin, Mitsubishi, Hitachi, etc.).

- Enables thermostat-style control of centralised AC from Home Assistant
- Required for any installation with VRV/VRF indoor units

### Core DALI

For **commercial lighting** with DALI ballasts and drivers.

- Controls DALI-addressed fixtures individually or in groups
- Use in offices, retail, hospitality where DALI infrastructure already exists

## Scaling Beyond One Gateway

Add a second (or third) gateway on the same Zigbee channel with different PAN IDs. In Home Assistant, each gateway is a separate ZHA/Z2M integration instance.

<Callout type="info">
  Pair mains-powered devices (switches, relays, panels) before battery sensors. Every mains device extends the Zigbee mesh — a dense mesh improves reliability for sensors at the edges.
</Callout>
"""


def for_installers_estimate_workflow() -> str:
    return """---
title: "Estimate Workflow"
description: "Step-by-step guide to creating a smart home estimate on pro.smartify.in — property details, AI device selection, and PDF generation."
---

Estimates are created in [**pro.smartify.in**](https://pro.smartify.in) using a 3-phase workflow. The output is a professional itemised quote with GST breakdown, ready to share with the client.

## Phase 1 — Property Details

<Steps>
<Step>
### Select or create a client contact
Search existing contacts or add a new one (name, phone, email).
</Step>
<Step>
### Enter property details
- **Property type:** Studio/1RK, 1BHK–7BHK+, Villa, Penthouse, Commercial
- **Carpet area** (sqft)
- **Construction status:** Pre-construction, Under Construction, Constructed, Under Renovation
</Step>
<Step>
### Upload floor plan (optional)
Upload a JPG or PNG floor plan. The AI analyses it to detect rooms and suggest device placement. You can adjust room polygons manually.
</Step>
<Step>
### Select automation categories
Choose which systems to include:
- Security &amp; Safety (sensors, presence detection)
- Comfort &amp; Climate (fans, AC, VRV)
- Lighting &amp; Atmosphere (dimmers, LED strips, motorised blinds)
- Energy Efficiency (retrofit relays, smart switching)
- Smart Living (wall switches, touch panels, IR control)
</Step>
<Step>
### Set technology preferences
- Protocol: Zigbee, Matter, KNX, WiFi, etc.
- Brand preferences (Smartify + 25 other brands supported)
- Expert installation toggle
</Step>
</Steps>

## Phase 2 — Device Selection

<Steps>
<Step>
### AI recommendation (optional)
Enable AI analysis to get an automatic device list based on property type, carpet area, and selected categories. The AI suggests SKUs, quantities, and room placement.
</Step>
<Step>
### Review and adjust
Browse the suggested list room by room. Add, remove, or change quantities. You can also search the full catalog manually and add any device.
</Step>
<Step>
### Add custom items
Add non-catalog items (third-party devices, accessories, labour) as custom line items.
</Step>
</Steps>

## Phase 3 — Report Generation

The platform automatically:

1. Fetches live pricing from the product catalog
2. Applies your org-level dealer pricing (up to 30% off MRP)
3. Calculates GST per item (rates: 5%, 12%, 18%, or 28% depending on HSN code)
4. Scores the project across 5 automation categories (0–5 stars each)
5. Generates a full PDF with itemised BOM, GST summary, and installation notes

## Sharing the Estimate

- **PDF share link** — send to client via WhatsApp or email directly from the platform
- **Status tracking** — move estimates through: Draft → Sent → Quoted → Won / Lost
- **Lead lock-in** — sharing an estimate with a client triggers 30-day lead exclusivity (prevents another installer from claiming the same lead)

## Pricing Rules

| Rule | Detail |
|---|---|
| Max dealer discount | 30% off MRP (Smartify products) |
| GST | Calculated per item based on HSN code |
| Custom items | Manually set price + GST rate |
| Estimate range | Low / Medium / High based on device mix |
"""


def for_installers_dealer() -> str:
    return """---
title: "Dealer Onboarding"
description: "Partnership tiers, onboarding steps, and the lead subscription model for Smartify installers."
---

## Smartify Pro — Installer Platform

[**pro.smartify.in**](https://pro.smartify.in) gives registered dealers access to:

- AI-powered smart home estimate builder
- Full product catalog with dealer pricing (up to 30% off MRP)
- Lead pipeline from Smartify's customer portals
- PDF estimate generation and client sharing
- Team management and CRM integrations (Zoho, Zapier, Make, Google Sheets, WhatsApp)

## Partnership Tiers

| | Franchisee Partner | Multi-brand Partner |
|---|---|---|
| **Annual fee** | ₹30,000 | ₹60,000 |
| **Commission** | 7.5% | 15% |
| **ROI guarantee** | — | Yes |
| **Demo kit** | Required (purchase) | Not required |
| **Training** | Required | — |
| **Uncovered locations** | Free leads | Free leads |
| **Qualification fee** | ₹2,500 | ₹2,500 |

## Onboarding Steps

<Steps>
<Step>
### Phone verification
Register at [pro.smartify.in](https://pro.smartify.in). Verify your phone number via OTP.
</Step>
<Step>
### Choose partnership type
Select Franchisee or Multi-brand Partner based on your business model.
</Step>
<Step>
### Business details
Enter company name, GST number, address, and contact information.
</Step>
<Step>
### Select service categories
Choose which automation categories you specialise in (Security, Lighting, Climate, etc.).
</Step>
<Step>
### Select serviceable locations
Pick the cities and pin codes you serve. Demand scoring is shown per location.
</Step>
<Step>
### Pay qualification fee
₹2,500 qualification fee to activate your account.
</Step>
<Step>
### Account active
Dashboard, estimate builder, and lead pipeline are immediately available.
</Step>
</Steps>

## Lead Subscription Model

Leads come from Smartify's customer portals and are distributed to registered installers in the relevant area.

### Location demand tiers

| Demand | Cities | Cost per lead |
|---|---|---|
| Uncovered | Any unsubscribed city | 0 credits (free) |
| Low | Kolkata, Jaipur, Lucknow, Patna, etc. | 10 credits |
| Medium | Hyderabad, Pune, Ahmedabad, Chennai, Kochi | 45 credits |
| High | Mumbai, Delhi, Bangalore | 120 credits |

### Monthly lead volume tiers

| Tier | Leads/month | Annual cost |
|---|---|---|
| Base | 6 (uncovered only) | Free |
| Tier 1 | 12 | ₹1,20,000/year |
| Tier 2 | 20 | ₹2,40,000/year |
| Tier 3 | 30 | ₹3,60,000/year |
| Tier 4 | 42 | ₹4,80,000/year |
| Tier 5 | 56 | ₹6,00,000/year |

### Boost campaigns (one-time paid lead batches)

| Spend | Expected leads |
|---|---|
| ₹5,000 | 7–12 |
| ₹10,000 | 15–25 |
| ₹15,000 | 20–35 |
| ₹20,000 | 30–50 |
| ₹25,000 | 35–60 |
| ₹30,000 | 45–75 |

### Lead rules

- **Lock-in:** Sharing an estimate with a client triggers 30-day exclusivity — no other installer can claim that lead
- **Referral:** Unused leads can be referred back for credit
- **Conversion minimum:** 15% conversion rate required to access additional leads
- **Pipeline cap:** Max 15 active pipeline leads per installer

## Contact

For dealer enquiries: **sales@smartify.in**
"""


def write_file(path: Path, content: str):
    # Generated files must stay inside content/docs. Catalog-derived path segments
    # (product slugs) are validated in product_slug(); this is the last-line check.
    if not path.resolve().is_relative_to(DOCS_DIR.resolve()):
        raise ValueError(f"refusing to write outside {DOCS_DIR}: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  ✓ {path.relative_to(SCRIPT_DIR)}")


def copy_images(src: Path, dest_dir: Path) -> tuple[int, int]:
    """Copy catalog PNGs into the served images directory; return (copied, skipped).

    public/images is served verbatim, so only regular files that live directly in
    the catalog images directory are copied, never what a symlink points at.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    count = skipped = 0
    for img in sorted(src.glob("*.png")):
        if img.is_symlink() or not img.is_file():
            print(f"  ⚠ skipped non-regular image: {img.name}")
            skipped += 1
            continue
        shutil.copy2(img, dest_dir / img.name, follow_symlinks=False)
        count += 1
    return count, skipped


def make_web_images() -> None:
    """Refresh public/images-web and lib/web-images.json from public/images."""
    subprocess.run(["node", str(Path(__file__).parent / "scripts" / "web-images.mjs")], check=True)


def normalize_known_catalog_discrepancies(product: dict) -> dict:
    """Preserve the verified IMS 609 correction until the catalog is updated."""
    if product.get("sku") != "38676065011":
        return product
    product = dict(product)
    product["name"] = "TOQ 10T+3S"
    description = dict(product.get("description") or {})
    for field, value in description.items():
        if isinstance(value, str):
            for old, new in (("TOQ 10T+2S", "TOQ 10T+3S"),
                             ("two integrated 6A utility sockets", "three integrated 6A utility sockets"),
                             ("dual power outlet", "triple power outlet"),
                             ("two sockets", "three sockets"),
                             ("two power outlets", "three power outlets"),
                             ("Sockets: 2 integrated", "Sockets: 3 integrated")):
                value = value.replace(old, new)
            description[field] = value
    product["description"] = description
    return product


def main():
    print("Loading products.json…")
    products = [normalize_known_catalog_discrepancies(p) for p in json.loads(PRODUCTS_JSON.read_text())]
    print(f"  {len(products)} products loaded")

    # Group products by output folder slug
    by_slug: dict[str, dict] = {}  # slug → {title, order, products: []}
    for p in products:
        primary_cat = (p.get("category") or ["Unknown"])[0]
        mapping = CATEGORY_MAP.get(primary_cat)
        if not mapping:
            print(f"  ⚠ No mapping for category: {primary_cat!r} ({p['name']})")
            continue
        slug = mapping["slug"]
        if slug not in by_slug:
            by_slug[slug] = {
                "title": mapping["title"],
                "order": mapping["order"],
                "products": [],
            }
        by_slug[slug]["products"].append(p)

    # ── Write top-level index ──────────────────────────────────────────────────
    print("\nWriting top-level index…")
    write_file(CONTENT_DIR / "index.mdx", top_level_index(by_slug))

    # ── Write getting-started ──────────────────────────────────────────────────
    print("\nWriting getting-started…")
    write_file(CONTENT_DIR / "getting-started.mdx", getting_started())

    # ── Write why-smartify ─────────────────────────────────────────────────────
    print("\nWriting why-smartify…")
    write_file(CONTENT_DIR / "why-smartify.mdx", why_smartify())

    # ── Write category pages ───────────────────────────────────────────────────
    for slug, data in sorted(by_slug.items(), key=lambda x: x[1]["order"]):
        cat_dir = CONTENT_DIR / slug
        title = data["title"]
        cat_products = sort_products(data["products"])
        print(f"\nWriting {slug}/ ({len(cat_products)} products)…")

        # index.mdx
        write_file(cat_dir / "index.mdx", category_index(slug, title, cat_products))

        # per-product pages
        page_slugs = []  # the folder itself links to index.mdx
        for p in cat_products:
            p_slug = product_slug(p)
            if p_slug in page_slugs:
                raise ValueError(f"duplicate product slug {p_slug!r} in {slug}/")
            write_file(cat_dir / f"{p_slug}.mdx", product_page(p, slug))
            page_slugs.append(p_slug)

        # meta.json
        meta = {"title": title, "pages": page_slugs}
        write_file(cat_dir / "meta.json", json.dumps(meta, indent=2))

    # ── Write support / warranty ───────────────────────────────────────────────
    print("\nWriting support & warranty…")
    write_file(CONTENT_DIR / "support.mdx", support_page())
    write_file(CONTENT_DIR / "warranty.mdx", warranty_page())

    # The installer pages are curated; only the wiring reference is generated.
    write_file(DOCS_DIR / "for-installers" / "wiring-reference.mdx", for_installers_wiring())

    # ── Write products meta.json ──────────────────────────────────────────────
    product_slugs = [s for s, _ in sorted(by_slug.items(), key=lambda x: x[1]["order"])]
    products_pages = [
        "index",
        "getting-started",
        "why-smartify",
        "---Catalog---",
        *product_slugs,
        "---Support---",
        "support",
        "warranty",
    ]
    write_file(
        CONTENT_DIR / "meta.json",
        json.dumps({
            "title": "Products",
            "description": "Smart home device catalog and guides",
            "root": True,
            "pages": products_pages,
        }, indent=2),
    )

    print("\n✓ All MDX files written")

    # ── Copy images ────────────────────────────────────────────────────────────
    print(f"\nCopying images from {IMAGES_SRC}…")
    PUBLIC_IMAGES.mkdir(parents=True, exist_ok=True)
    count, skipped = copy_images(IMAGES_SRC, PUBLIC_IMAGES)
    print(f"  ✓ {count} images copied to public/images/" + (f" ({skipped} skipped)" if skipped else ""))

    print("\nMaking small WebP copies for the pages…")
    make_web_images()

    print("\n✅ Done! Run `npm install && npm run dev` to start the site.")


if __name__ == "__main__":
    main()
