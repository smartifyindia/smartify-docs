"""Product, category and landing page structure, checked on the generator and on the committed pages."""
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import generate_docs as g  # noqa: E402

DOCS = ROOT / "content" / "docs"


def product(name, **over):
    return {"name": name, "slug": g.slugify(name), "protocol": "Zigbee 3.0", "pricing": {}, "specs": {}, **over}


def heading_ids(text):
    """Anchor ids the site gives to a page's headings."""
    return {
        re.sub(r"[^\w\- ]", "", heading.lower()).strip().replace(" ", "-")
        for heading in re.findall(r"(?m)^#{2,4} (.+)$", text)
    }


class GeneratedStructure(unittest.TestCase):
    def test_products_sort_by_range_then_number(self):
        names = ["Interface 10", "TOQ 10T", "TOQ 8T", "Interface 4", "TOQ 4T+1S", "TOQ 4T"]
        self.assertEqual(
            [p["name"] for p in g.sort_products([product(n) for n in names])],
            ["TOQ 4T", "TOQ 4T+1S", "TOQ 8T", "TOQ 10T", "Interface 4", "Interface 10"],
        )

    def test_description_is_not_repeated_in_the_body(self):
        page = g.product_page(product("X", description={"technical": "First line.\n\nMore detail."}), "sensors")
        self.assertEqual(page.count("First line."), 1)
        self.assertIn("## Description\n\nMore detail.", page)

    def test_specifications_come_before_description(self):
        page = g.product_page(product("X", description={"technical": "A.\n\nB."}, specs={"channels": "4"}), "panels")
        self.assertLess(page.index("## Specifications"), page.index("## Description"))

    def test_toq_box_sizes_match_the_published_specs(self):
        page = g.product_page(product("TOQ 4T"), "panels")
        self.assertIn("| GI box | 2M |", page)
        self.assertIn("| Furniture cut-out (W × H) | 54 × 56 mm |", page)

    def test_pairing_link_only_where_a_procedure_applies(self):
        self.assertTrue(g.pairing_link(product("TOQ 4T"), "panels").endswith("#toq-panels"))
        self.assertTrue(g.pairing_link(product("TAC SH"), "retrofit").endswith("#tac-switches"))
        self.assertTrue(g.pairing_link(product("Aware Wave Pro"), "sensors").endswith("#mmwave-sensors"))
        self.assertNotIn("#", g.pairing_link(product("Layer Shutter"), "retrofit"))
        self.assertIsNone(g.pairing_link(product("TAC F", protocol=None), "switches"))
        self.assertIsNone(g.pairing_link(product("Core LAN"), "gateways"))

    def test_product_gets_only_its_own_section_of_a_shared_guide(self):
        guide = g.install_guide_for("Aware Contact", "sensors")
        self.assertIn("### Contact Sensor", guide)
        self.assertNotIn("### Motion Sensor", guide)
        for name, slug in (("Core LAN", "gateways"), ("Aware Wave", "sensors")):
            self.assertEqual(g.install_guide_for(name, slug).count("### "), 1)
        self.assertEqual(g.install_guide_for("Core Matter", "gateways"), g.INSTALL_GUIDES["gateways"])


class CommittedPages(unittest.TestCase):
    def test_internal_links_and_anchors_resolve(self):
        pages = {}
        for path in DOCS.rglob("*.mdx"):
            route = "/docs/" + str(path.relative_to(DOCS).with_suffix(""))
            pages[route.removesuffix("/index")] = path.read_text()
        broken = []
        for route, text in pages.items():
            for target in re.findall(r"""(?:\]\(|href=")(/docs[^)"\s]*)""", text):
                page, _, anchor = target.partition("#")
                if page not in pages or (anchor and anchor not in heading_ids(pages[page])):
                    broken.append(f"{route} -> {target}")
        self.assertEqual(broken, [])

    def test_card_photos_exist(self):
        for path in (DOCS / "products").rglob("index.mdx"):
            for image in re.findall(r'image="/images/([^"]+)"', path.read_text()):
                self.assertTrue((ROOT / "public/images" / image.replace("%20", " ")).is_file(), image)

    def test_every_photo_has_current_small_copies(self):
        """A photo added or replaced without `npm run images` would load slowly or show the old one."""
        manifest = json.loads((ROOT / "lib/web-images.json").read_text())
        photos = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT / "public/images").glob("*.png")}
        self.assertEqual({name: entry["sha256"] for name, entry in manifest.items()}, photos)
        for name, entry in manifest.items():
            for size, limit in (("thumb", 15_000), ("page", 60_000), ("zoom", 120_000)):
                self.assertLess((ROOT / "public/images-web" / entry[size]).stat().st_size, limit, f"{name} {size}")

    def test_sidebar_does_not_repeat_the_category_as_its_first_page(self):
        for path in (DOCS / "products").glob("*/meta.json"):
            self.assertNotIn("index", json.loads(path.read_text())["pages"], path)


if __name__ == "__main__":
    unittest.main()
