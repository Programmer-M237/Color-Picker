# Spectrum — Advanced Color Management

Spectrum is a desktop color utility for exploring, matching, and managing color palettes. It offers an interactive color picker, harmony generators, variations, a dynamic matching color wheel, contrast checker, and a persistent palette sidebar for collecting swatches.

## Features

- Interactive color picker (sliders + wheel) with live updates
- Dynamic Matching Wheel: click a hue to draw matching relationships and update suggested swatches
- Harmony generators: complementary, split complementary, triadic, tetradic, square, pentadic, analogous, monochromatic
- Variations: lightness/saturation variants for quick palette tuning
- Contrast checker for accessibility (WCAG contrast ratios)
- Palette sidebar: save and name swatches
- Demo: `docs/matching_wheel_demo.html` — a standalone visual explanation of matching behaviors

## Tech Stack

- Python 3
- PySide6 (Qt for Python)
- Core color utilities in `core/`
- UI in `ui/widgets/`

## Quick start

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   # or CMD
   .\.venv\Scripts\activate.bat
   ```

2. Install dependencies (if you have a `requirements.txt`):

   ```bash
   pip install -r requirements.txt
   # if no requirements file, at minimum install:
   pip install PySide6
   ```

3. Run the app:

   ```bash
   python main.py
   ```

## Project Layout

- `main.py` — application entry point
- `ui/` — user interface modules and widgets
- `ui/widgets/matching_wheel_tab.py` — dynamic matching wheel implementation
- `core/` — color utilities and library matching helpers
- `docs/` — demos and documentation artifacts (see `docs/matching_wheel_demo.html`)

## Contributing

1. Fork the repository and create a feature branch.
2. Run the app locally and verify your change.
3. Open a pull request with a description of the change and screenshots or a short demo GIF for UI changes.

## License

Add a `LICENSE` file with your preferred license (MIT recommended) and include the LICENSE name here.

---

If you want, I can also add a `requirements.txt`, a MIT `LICENSE` file, or commit this README to the repository. Which would you like next?