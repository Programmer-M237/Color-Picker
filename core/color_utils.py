import colorsys
import math

def hex_to_rgb(hex_str):
    """Convert HEX string (#RRGGBB or RRGGBB) to RGB tuple (0-255)."""
    hex_str = hex_str.lstrip('#')
    if len(hex_str) == 3:
        hex_str = ''.join([c*2 for c in hex_str])
    if len(hex_str) != 6:
        raise ValueError("Invalid HEX color format")
    val = int(hex_str, 16)
    return (val >> 16) & 0xFF, (val >> 8) & 0xFF, val & 0xFF

def rgb_to_hex(r, g, b):
    """Convert RGB (0-255) to HEX string (#RRGGBB)."""
    r, g, b = int(round(r)), int(round(g)), int(round(b))
    r = max(0, min(255, r))
    g = max(0, min(255, g))
    b = max(0, min(255, b))
    return f"#{r:02X}{g:02X}{b:02X}"

def rgb_to_hsv(r, g, b):
    """Convert RGB (0-255) to HSV tuple (H: 0-360, S: 0-100, V: 0-100)."""
    r_norm, g_norm, b_norm = r / 255.0, g / 255.0, b / 255.0
    h, s, v = colorsys.rgb_to_hsv(r_norm, g_norm, b_norm)
    return int(round(h * 360)) % 360, int(round(s * 100)), int(round(v * 100))

def hsv_to_rgb(h, s, v):
    """Convert HSV (H: 0-360, S: 0-100, V: 0-100) to RGB tuple (0-255)."""
    h_norm = (h % 360) / 360.0
    s_norm = max(0.0, min(100.0, s)) / 100.0
    v_norm = max(0.0, min(100.0, v)) / 100.0
    r, g, b = colorsys.hsv_to_rgb(h_norm, s_norm, v_norm)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))

def rgb_to_hsl(r, g, b):
    """Convert RGB (0-255) to HSL tuple (H: 0-360, S: 0-100, L: 0-100)."""
    r_norm, g_norm, b_norm = r / 255.0, g / 255.0, b / 255.0
    h, l, s = colorsys.rgb_to_hls(r_norm, g_norm, b_norm)
    return int(round(h * 360)) % 360, int(round(s * 100)), int(round(l * 100))

def hsl_to_rgb(h, s, l):
    """Convert HSL (H: 0-360, S: 0-100, L: 0-100) to RGB tuple (0-255)."""
    h_norm = (h % 360) / 360.0
    s_norm = max(0.0, min(100.0, s)) / 100.0
    l_norm = max(0.0, min(100.0, l)) / 100.0
    r, g, b = colorsys.hls_to_rgb(h_norm, l_norm, s_norm)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))

def rgb_to_cmyk(r, g, b):
    """Convert RGB (0-255) to CMYK tuple (0-100)."""
    r_norm, g_norm, b_norm = r / 255.0, g / 255.0, b / 255.0
    k = 1.0 - max(r_norm, g_norm, b_norm)
    if k == 1.0:
        return 0, 0, 0, 100
    c = (1.0 - r_norm - k) / (1.0 - k)
    m = (1.0 - g_norm - k) / (1.0 - k)
    y = (1.0 - b_norm - k) / (1.0 - k)
    return int(round(c * 100)), int(round(m * 100)), int(round(y * 100)), int(round(k * 100))

def cmyk_to_rgb(c, m, y, k):
    """Convert CMYK (0-100) to RGB tuple (0-255)."""
    c_norm = c / 100.0
    m_norm = m / 100.0
    y_norm = y / 100.0
    k_norm = k / 100.0
    r = 255 * (1.0 - c_norm) * (1.0 - k_norm)
    g = 255 * (1.0 - m_norm) * (1.0 - k_norm)
    b = 255 * (1.0 - y_norm) * (1.0 - k_norm)
    return int(round(r)), int(round(g)), int(round(b))

# --- Harmonies (using HSL representation) ---

def get_complementary(h, s, l):
    """Complementary: 180 degrees apart."""
    return [
        (h, s, l),
        ((h + 180) % 360, s, l)
    ]

def get_monochromatic(h, s, l, count=5):
    """Monochromatic: Same Hue, varying Lightness and Saturation."""
    colors = []
    # Generate variations in lightness
    for i in range(count):
        # Scale lightness between 15% and 85%
        new_l = int(15 + (70 * i / (count - 1)))
        # Slightly vary saturation to keep it interesting
        new_s = int(max(10, min(100, s - 10 + (20 * i / (count - 1)))))
        colors.append((h, new_s, new_l))
    return colors

def get_analogous(h, s, l):
    """Analogous: 30 degrees apart, total 3 colors."""
    return [
        ((h - 30) % 360, s, l),
        (h, s, l),
        ((h + 30) % 360, s, l)
    ]

def get_split_complementary(h, s, l):
    """Split complementary: Base + 150 & 210 degrees."""
    return [
        (h, s, l),
        ((h + 150) % 360, s, l),
        ((h + 210) % 360, s, l)
    ]

def get_triadic(h, s, l):
    """Triadic: 120 degrees apart, total 3 colors."""
    return [
        (h, s, l),
        ((h + 120) % 360, s, l),
        ((h + 240) % 360, s, l)
    ]

def get_tetradic(h, s, l):
    """Tetradic (Rectangle): Base, +30, +180, +210 degrees."""
    return [
        (h, s, l),
        ((h + 30) % 360, s, l),
        ((h + 180) % 360, s, l),
        ((h + 210) % 360, s, l)
    ]

# --- Variations ---

def get_shades(r, g, b, steps=10):
    """Get shades (mix with black from 0% to 100%)."""
    shades = []
    for i in range(steps):
        factor = i / float(steps - 1)
        # 1.0 factor is black
        new_r = int(r * (1.0 - factor))
        new_g = int(g * (1.0 - factor))
        new_b = int(b * (1.0 - factor))
        shades.append((new_r, new_g, new_b))
    return shades

def get_tints(r, g, b, steps=10):
    """Get tints (mix with white from 0% to 100%)."""
    tints = []
    for i in range(steps):
        factor = i / float(steps - 1)
        # 1.0 factor is white
        new_r = int(r + (255 - r) * factor)
        new_g = int(g + (255 - g) * factor)
        new_b = int(b + (255 - b) * factor)
        tints.append((new_r, new_g, new_b))
    return tints

def get_tones(r, g, b, steps=10):
    """Get tones (mix with medium grey (128,128,128) from 0% to 100%)."""
    tones = []
    for i in range(steps):
        factor = i / float(steps - 1)
        # 1.0 factor is grey
        new_r = int(r + (128 - r) * factor)
        new_g = int(g + (128 - g) * factor)
        new_b = int(b + (128 - b) * factor)
        tones.append((new_r, new_g, new_b))
    return tones

def get_saturations(h, s, l, steps=10):
    """Get saturation variations from 0% to 100%."""
    sats = []
    for i in range(steps):
        new_s = int(100 * i / (steps - 1))
        sats.append((h, new_s, l))
    return sats

# --- WCAG 2.1 Contrast & Accessibility ---

def calculate_luminance(r, g, b):
    """Calculate relative luminance for WCAG contrast formula."""
    # Convert 8-bit sRGB to linear RGB
    colors = [r / 255.0, g / 255.0, b / 255.0]
    linear = []
    for c in colors:
        if c <= 0.03928:
            linear.append(c / 12.92)
        else:
            linear.append(((c + 0.055) / 1.055) ** 2.4)
    # Relative luminance formula
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

def calculate_contrast_ratio(rgb1, rgb2):
    """Calculate WCAG 2.1 contrast ratio between two colors."""
    l1 = calculate_luminance(*rgb1)
    l2 = calculate_luminance(*rgb2)
    # L1 must be the lighter color, L2 the darker
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)

def check_wcag_compliance(contrast_ratio):
    """Return WCAG compliance status for different text sizes."""
    # Contrast ratio requirements:
    # AA Normal Text (under 18pt / 24px): 4.5:1
    # AA Large Text (18pt/24px or 14pt/19px bold): 3.0:1
    # AAA Normal Text: 7.0:1
    # AAA Large Text: 4.5:1
    return {
        "AA_normal": contrast_ratio >= 4.5,
        "AA_large": contrast_ratio >= 3.0,
        "AAA_normal": contrast_ratio >= 7.0,
        "AAA_large": contrast_ratio >= 4.5,
        "ratio": round(contrast_ratio, 2)
    }
