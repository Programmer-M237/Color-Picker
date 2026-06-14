import json
from core.color_utils import rgb_to_hex

def export_to_tailwind(palette):
    """
    Export palette as a Tailwind CSS config JSON snippet.
    palette: list of dicts: [{'name': 'Color Name', 'rgb': (r,g,b)}]
    """
    config = {}
    for idx, item in enumerate(palette):
        name = item.get('name', f'color-{idx+1}').lower().replace(' ', '-')
        hex_val = rgb_to_hex(*item['rgb'])
        config[name] = hex_val
    
    tailwind_js = "module.exports = {\n  theme: {\n    extend: {\n      colors: {\n"
    for k, v in config.items():
        tailwind_js += f"        '{k}': '{v}',\n"
    tailwind_js += "      }\n    }\n  }\n}"
    return tailwind_js

def export_to_css(palette):
    """Export palette as CSS Custom Properties (variables)."""
    css = ":root {\n"
    for idx, item in enumerate(palette):
        name = item.get('name', f'color-{idx+1}').lower().replace(' ', '-')
        hex_val = rgb_to_hex(*item['rgb'])
        css += f"  --{name}: {hex_val};\n"
    css += "}"
    return css

def export_to_scss(palette):
    """Export palette as SCSS variables."""
    scss = ""
    for idx, item in enumerate(palette):
        name = item.get('name', f'color-{idx+1}').lower().replace(' ', '-')
        hex_val = rgb_to_hex(*item['rgb'])
        scss += f"${name}: {hex_val};\n"
    return scss

def export_to_json(palette):
    """Export palette as JSON list of colors with RGB and HEX values."""
    output = []
    for idx, item in enumerate(palette):
        name = item.get('name', f'Color {idx+1}')
        hex_val = rgb_to_hex(*item['rgb'])
        output.append({
            "name": name,
            "hex": hex_val,
            "rgb": item['rgb']
        })
    return json.dumps(output, indent=2)

def export_to_svg(palette):
    """
    Export palette as an SVG color palette layout.
    Each color is rendered as a rectangle with text details.
    """
    width = 120 * len(palette) + 40
    height = 200
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">\n'
    svg += '  <rect width="100%" height="100%" fill="#1E2022"/>\n'
    
    for idx, item in enumerate(palette):
        name = item.get('name', f'Color {idx+1}')
        hex_val = rgb_to_hex(*item['rgb'])
        x = 20 + idx * 120
        y = 20
        # Color rectangle
        svg += f'  <rect x="{x}" y="{y}" width="100" height="100" rx="8" fill="{hex_val}"/>\n'
        # Color Name
        svg += f'  <text x="{x + 50}" y="{y + 120}" fill="#FFFFFF" font-family="system-ui, sans-serif" font-size="12" text-anchor="middle" font-weight="bold">{name}</text>\n'
        # Color HEX
        svg += f'  <text x="{x + 50}" y="{y + 140}" fill="#8C9093" font-family="system-ui, sans-serif" font-size="11" text-anchor="middle">{hex_val}</text>\n'
        # Color RGB
        r, g, b = item['rgb']
        svg += f'  <text x="{x + 50}" y="{y + 155}" fill="#8C9093" font-family="system-ui, sans-serif" font-size="9" text-anchor="middle">rgb({r}, {g}, {b})</text>\n'
        
    svg += '</svg>'
    return svg
