import unittest
from core.color_utils import (hex_to_rgb, rgb_to_hex, rgb_to_hsv, hsv_to_rgb,
                             rgb_to_hsl, hsl_to_rgb, rgb_to_cmyk, cmyk_to_rgb,
                             calculate_contrast_ratio, check_wcag_compliance)

class TestColorUtils(unittest.TestCase):
    
    def test_hex_conversions(self):
        # Normal
        self.assertEqual(hex_to_rgb("#FF0000"), (255, 0, 0))
        self.assertEqual(hex_to_rgb("00FF00"), (0, 255, 0))
        self.assertEqual(hex_to_rgb("#0000FF"), (0, 0, 255))
        
        # Shorthand hex
        self.assertEqual(hex_to_rgb("#FFF"), (255, 255, 255))
        
        # Roundtrip
        self.assertEqual(rgb_to_hex(255, 0, 0), "#FF0000")
        self.assertEqual(rgb_to_hex(0, 255, 0), "#00FF00")
        
        # Invalid
        with self.assertRaises(ValueError):
            hex_to_rgb("#GG0000")
        with self.assertRaises(ValueError):
            hex_to_rgb("#FF000")

    def test_hsl_conversions(self):
        # Red
        h, s, l = rgb_to_hsl(255, 0, 0)
        self.assertEqual(h, 0)
        self.assertEqual(s, 100)
        self.assertEqual(l, 50)
        
        # Roundtrip
        r, g, b = hsl_to_rgb(180, 50, 50)
        h2, s2, l2 = rgb_to_hsl(r, g, b)
        self.assertAlmostEqual(h2, 180, delta=2)
        self.assertAlmostEqual(s2, 50, delta=2)
        self.assertAlmostEqual(l2, 50, delta=2)

    def test_hsv_conversions(self):
        # Red
        h, s, v = rgb_to_hsv(255, 0, 0)
        self.assertEqual(h, 0)
        self.assertEqual(s, 100)
        self.assertEqual(v, 100)
        
        # Roundtrip
        r, g, b = hsv_to_rgb(240, 75, 80)
        h2, s2, v2 = rgb_to_hsv(r, g, b)
        self.assertAlmostEqual(h2, 240, delta=2)
        self.assertAlmostEqual(s2, 75, delta=2)
        self.assertAlmostEqual(v2, 80, delta=2)

    def test_cmyk_conversions(self):
        # White
        self.assertEqual(rgb_to_cmyk(255, 255, 255), (0, 0, 0, 0))
        # Black
        self.assertEqual(rgb_to_cmyk(0, 0, 0), (0, 0, 0, 100))
        
        # Roundtrip
        c, m, y, k = rgb_to_cmyk(100, 150, 200)
        r, g, b = cmyk_to_rgb(c, m, y, k)
        self.assertAlmostEqual(r, 100, delta=2)
        self.assertAlmostEqual(g, 150, delta=2)
        self.assertAlmostEqual(b, 200, delta=2)

    def test_contrast_ratio(self):
        # Black on White contrast should be 21:1
        black = (0, 0, 0)
        white = (255, 255, 255)
        ratio = calculate_contrast_ratio(black, white)
        self.assertAlmostEqual(ratio, 21.0, delta=0.1)

        # White on White contrast should be 1:1
        ratio_same = calculate_contrast_ratio(white, white)
        self.assertAlmostEqual(ratio_same, 1.0, delta=0.01)

        # Compliance checks
        checks = check_wcag_compliance(ratio)
        self.assertTrue(checks["AA_normal"])
        self.assertTrue(checks["AAA_normal"])
        
        checks_low = check_wcag_compliance(1.5)
        self.assertFalse(checks_low["AA_normal"])
        self.assertFalse(checks_low["AAA_normal"])

if __name__ == '__main__':
    unittest.main()
