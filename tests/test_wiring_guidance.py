import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('generate_docs', Path(__file__).resolve().parents[1] / 'generate_docs.py')
docs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(docs)

class WiringGuidanceTests(unittest.TestCase):
    def test_tac_sh_does_not_receive_retrofit_terminal_instructions(self):
        product = {'name': 'TAC SH', 'slug': 'tac-sh', 'specs': {}, 'pricing': {}}
        page = docs.product_page(product, 'retrofit')
        self.assertNotIn('retrofit module sits', page)
        self.assertNotIn('M1, M2', page)
        self.assertIn('device-specific wiring diagram', page)

    def test_corrected_toq_panel_name_survives_regeneration(self):
        product = {'sku': '38676065011', 'name': 'TOQ 10T+2S', 'description': {'consumer': 'Ten circuits, two sockets.', 'technical': 'two integrated 6A utility sockets, alongside dual power outlet access.'}}
        corrected = docs.normalize_known_catalog_discrepancies(product)
        self.assertEqual(corrected['name'], 'TOQ 10T+3S')
        self.assertIn('three integrated 6A utility sockets', corrected['description']['technical'])
        self.assertEqual(product['name'], 'TOQ 10T+2S')

    def test_product_index_category_links_are_absolute(self):
        page = docs.top_level_index({'switches': {'title': 'Switches', 'order': 1, 'products': []}})
        self.assertIn('/docs/products/switches', page)

    def test_product_cards_link_to_actual_product_routes(self):
        page = docs.category_index('switches', 'Switches', [{'name': 'TAC 1', 'slug': 'tac-1'}])
        self.assertIn('/docs/products/switches/tac-1', page)

    def test_general_introduction_does_not_claim_neutral_is_unnecessary(self):
        self.assertNotIn('Neutral wire is **not required**', docs.why_smartify())

    def test_installer_reference_avoids_universal_neutral_and_shutter_rating(self):
        page = docs.for_installers_wiring()
        self.assertNotIn('without a neutral wire', page)
        self.assertNotIn('Shutter module | 5A', page)
        self.assertNotIn('No neutral required', page)
        self.assertIn('device-specific wiring diagram', page)

if __name__ == '__main__':
    unittest.main()
