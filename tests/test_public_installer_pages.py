"""Pages and data written from internal sources must never carry prices or internal names."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
INSTALLERS = ROOT / 'content/docs/for-installers'
FILES = [INSTALLERS / 'estimation-rules.mdx', INSTALLERS / 'specs-reference.mdx',
         INSTALLERS / 'technical-answers.mdx', ROOT / 'public/smartify-specs.json']
FORBIDDEN = re.compile(r'₹|\bRs(?:\.\s*|\s+)\d|\bINR\b|\bSRP\b|\bGST\b|\bDP\b|\bB2B\b|\blanding\b|discount(?!inued)|sslip\.io|\bvendor price\b', re.I)


class PublicInstallerPagesTests(unittest.TestCase):
    def test_no_prices_or_internal_terms(self):
        for path in FILES:
            with self.subTest(path.name):
                self.assertEqual(FORBIDDEN.findall(path.read_text(encoding='utf-8')), [])

    def test_specs_data_agrees_with_the_specs_page(self):
        page = (INSTALLERS / 'specs-reference.mdx').read_text(encoding='utf-8')
        products = json.loads((ROOT / 'public/smartify-specs.json').read_text(encoding='utf-8'))['products']
        for p in products:
            if p.get('discontinued'):
                continue
            with self.subTest(p['name']):
                row = next((l for l in page.splitlines() if l.startswith(f"| {p['name']} | {p['sku']} |")), None)
                self.assertIsNotNone(row, 'product has no row on the specs page')
                if p['range'] == 'TOQ':
                    cells = [c.strip().replace('×', 'x') for c in row.strip('|').split('|')]
                    self.assertEqual(cells[4:], [p['gi_box'], p['plate_size_mm'], p['furniture_cutout_mm']])


if __name__ == '__main__':
    unittest.main()
