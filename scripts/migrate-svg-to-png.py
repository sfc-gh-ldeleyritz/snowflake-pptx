#!/usr/bin/env python3
"""One-off migration: convert all SVGs in assets/svg/ to PNGs in assets/icons/.

Uses Playwright (headless Chromium) since libcairo is not available on this Windows host.
"""

import sys
from pathlib import Path


def main():
    script_dir = Path(__file__).resolve().parent.parent
    svg_dir = script_dir / "assets" / "svg"
    icons_dir = script_dir / "assets" / "icons"

    if not svg_dir.exists():
        print(f"ERROR: SVG directory not found: {svg_dir}")
        sys.exit(1)

    icons_dir.mkdir(parents=True, exist_ok=True)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("ERROR: playwright not installed. Run: pip install playwright && playwright install chromium")
        sys.exit(1)

    svgs = sorted(svg_dir.glob("*.svg"))
    print(f"Found {len(svgs)} SVG files in {svg_dir}")

    success = 0
    failed = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 512, "height": 512})

        for svg_path in svgs:
            png_name = svg_path.stem + ".png"
            png_path = icons_dir / png_name

            try:
                # Use forward slashes for file:/// URL on Windows
                url = "file:///" + svg_path.as_posix()
                page.goto(url)
                page.screenshot(
                    path=str(png_path),
                    clip={"x": 0, "y": 0, "width": 512, "height": 512},
                )
                success += 1
                print(f"  OK   {svg_path.name} -> {png_name}")
            except Exception as e:
                failed.append((svg_path.name, str(e)))
                print(f"  FAIL {svg_path.name}: {e}")

        browser.close()

    print(f"\nConverted {success}/{len(svgs)} icons.")
    if failed:
        print(f"Failed ({len(failed)}):")
        for name, err in failed:
            print(f"  {name}: {err}")
        sys.exit(1)

    print("\nVerifying PNGs...")
    for svg_path in svgs:
        png_path = icons_dir / (svg_path.stem + ".png")
        if not png_path.exists():
            print(f"  MISSING: {png_path}")
            sys.exit(1)
        if png_path.stat().st_size < 100:
            print(f"  SUSPICIOUS (tiny): {png_path} ({png_path.stat().st_size} bytes)")

    print(f"All {success} PNGs verified.")


if __name__ == "__main__":
    main()
