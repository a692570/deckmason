#!/usr/bin/env python3
"""Read a .pptx file into JSON that an agent can use as source material.

    python3 scripts/pptx_import.py old.pptx [-o old.json]

Writes titles, text with indent levels, tables, speaker notes, background color,
theme colors, and theme fonts. Saves pictures to a folder named after the output
file, such as old-images/. Goes inside groups. Prints a warning and adds an entry to
"not_read" for anything it cannot extract, such as charts and SmartArt.

Positions and sizes are in pixels at 96 per inch.

Needs python-pptx. references/export.md has the setup commands.
"""

import argparse
import json
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

# python-pptx is required
try:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
except ImportError:
    print("ERROR: python-pptx is not installed.", file=sys.stderr)
    print("Set up a virtual environment once:", file=sys.stderr)
    print("  python3 -m venv ~/.deckmason", file=sys.stderr)
    print("  ~/.deckmason/bin/pip install playwright python-pptx pillow", file=sys.stderr)
    print("Then run this command again with ~/.deckmason/bin/python in place of python3.", file=sys.stderr)
    sys.exit(1)


# XML namespaces used in OOXML theme files
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def emu_to_px(emu_value):
    """Convert EMU (English Metric Units) to pixels at 96 DPI."""
    if emu_value is None:
        return 0
    # 1 inch = 914400 EMU, 1 inch = 96 px at 96 DPI
    return round(emu_value / 914400 * 96)


def rgb_to_hex(rgb):
    """Convert an RGBColor to a hex string like #ff0000."""
    if rgb is None:
        return None
    return "#{:02x}{:02x}{:02x}".format(rgb[0], rgb[1], rgb[2])


def extract_theme_from_pptx(pptx_path):
    """
    Extract theme colors and fonts from theme1.xml inside the pptx archive.

    The theme file lives at ppt/theme/theme1.xml and contains:
    - <a:clrScheme> with dk1, lt1, dk2, lt2, accent1-6
    - <a:fontScheme> with majorFont and minorFont
    """
    theme = {"colors": {}, "fonts": {}}

    try:
        with zipfile.ZipFile(pptx_path, "r") as zf:
            # Find the theme file
            theme_path = None
            for name in zf.namelist():
                if name.startswith("ppt/theme/") and name.endswith(".xml"):
                    theme_path = name
                    break

            if theme_path is None:
                print("WARNING: No theme file found in pptx", file=sys.stderr)
                return theme

            theme_data = zf.read(theme_path)
            root = ET.fromstring(theme_data)

            # Extract color scheme
            clr_scheme = root.find(".//a:clrScheme", NS)
            if clr_scheme is not None:
                color_names = ["dk1", "lt1", "dk2", "lt2",
                               "accent1", "accent2", "accent3", "accent4",
                               "accent5", "accent6", "hlink", "folHlink"]
                for color_name in color_names:
                    elem = clr_scheme.find("a:{}".format(color_name), NS)
                    if elem is not None:
                        # Color can be <a:srgbClr val="RRGGBB"/> or <a:sysClr val="windowText" lastClr="000000"/>
                        srgb = elem.find("a:srgbClr", NS)
                        sysclr = elem.find("a:sysClr", NS)
                        if srgb is not None:
                            hex_val = srgb.get("val", "")
                            if hex_val:
                                theme["colors"][color_name] = "#{}".format(hex_val.lower())
                        elif sysclr is not None:
                            hex_val = sysclr.get("lastClr", "")
                            if hex_val:
                                theme["colors"][color_name] = "#{}".format(hex_val.lower())

            # Extract font scheme
            font_scheme = root.find(".//a:fontScheme", NS)
            if font_scheme is not None:
                major_font = font_scheme.find("a:majorFont/a:latin", NS)
                minor_font = font_scheme.find("a:minorFont/a:latin", NS)
                if major_font is not None:
                    theme["fonts"]["major"] = major_font.get("typeface", "")
                if minor_font is not None:
                    theme["fonts"]["minor"] = minor_font.get("typeface", "")

    except zipfile.BadZipFile:
        print("WARNING: Could not read pptx as zip archive for theme extraction", file=sys.stderr)
    except ET.ParseError:
        print("WARNING: Could not parse theme1.xml", file=sys.stderr)

    return theme


def walk(shapes):
    """Yield every shape, going inside groups."""
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(shape.shapes)
        else:
            yield shape


def read_shape(shape, slide_data, image_dir):
    """Add one shape's text, table, or picture to the slide data."""
    number = slide_data["index"] + 1
    box = {"left": emu_to_px(shape.left), "top": emu_to_px(shape.top),
           "width": emu_to_px(shape.width), "height": emu_to_px(shape.height)}

    if getattr(shape, "has_table", False) and shape.has_table:
        slide_data["tables"].append([[cell.text.strip() for cell in row.cells] for row in shape.table.rows])
        return

    try:
        image = shape.image
    except (AttributeError, ValueError, KeyError):
        image = None
    if image is not None:
        os.makedirs(image_dir, exist_ok=True)
        name = "{:02d}-{}.{}".format(number, len(slide_data["images"]) + 1, image.ext)
        with open(os.path.join(image_dir, name), "wb") as f:
            f.write(image.blob)
        alt = shape._element.xpath(".//p:cNvPr")[0].get("descr", "")
        slide_data["images"].append(dict(box, path=os.path.join(os.path.basename(image_dir), name), alt=alt))
        return

    if not shape.has_text_frame:
        if shape.shape_type not in (MSO_SHAPE_TYPE.LINE, MSO_SHAPE_TYPE.FREEFORM):
            kind = str(shape.shape_type).split(" ")[0].lower() if shape.shape_type else "diagram or embedded object"
            print("  WARNING: slide {}: could not read a {} named {!r}".format(number, kind, shape.name), file=sys.stderr)
            slide_data["not_read"].append("{}: {}".format(kind, shape.name))
        return

    text = shape.text_frame.text.strip()
    if not text:
        return
    role = str(shape.placeholder_format.type).lower() if shape.is_placeholder else ""
    if "subtitle" in role:
        slide_data["subtitle"] = text
    elif "title" in role and not slide_data["title"]:
        slide_data["title"] = text
    else:
        for para in shape.text_frame.paragraphs:
            if para.text.strip():
                slide_data["paragraphs"].append({"text": para.text.strip(), "level": para.level})


def extract_slide_data(slide, index, image_dir):
    """Extract all relevant data from a single slide."""
    slide_data = {
        "index": index,
        "layout": "",
        "title": "",
        "subtitle": "",
        "paragraphs": [],
        "tables": [],
        "images": [],
        "not_read": [],
        "notes": "",
        "background_color": None,
    }

    # Layout name
    try:
        slide_data["layout"] = slide.slide_layout.name
    except (AttributeError, KeyError):
        slide_data["layout"] = "Unknown"

    # Background color
    try:
        bg = slide.background
        fill = bg.fill
        if fill.type is not None and str(fill.type) != "MSO_FILL.NONE (0)":
            try:
                fore = fill.fore_color
                if fore is not None:
                    slide_data["background_color"] = rgb_to_hex(fore.rgb)
            except (TypeError, AttributeError):
                pass
    except (AttributeError, KeyError, TypeError):
        pass

    for shape in walk(slide.shapes):
        read_shape(shape, slide_data, image_dir)

    # Extract speaker notes
    try:
        if slide.has_notes_slide:
            notes_tf = slide.notes_slide.notes_text_frame
            notes_text = notes_tf.text.strip()
            if notes_text:
                slide_data["notes"] = notes_text
    except (AttributeError, KeyError):
        pass

    return slide_data


def import_pptx(pptx_path, output_path):
    """Main import function: read pptx, extract data, write JSON."""
    if not os.path.exists(pptx_path):
        print("ERROR: File not found: {}".format(pptx_path), file=sys.stderr)
        sys.exit(1)

    print("Importing: {}".format(pptx_path))

    # Extract theme colors and fonts from the raw zip
    theme = extract_theme_from_pptx(pptx_path)
    print("  Theme colors found: {}".format(len(theme["colors"])))
    print("  Theme fonts found: {}".format(len(theme["fonts"])))

    # Open with python-pptx and extract slide data
    prs = Presentation(pptx_path)
    print("  Slides found: {}".format(len(prs.slides)))

    slides_data = []
    image_dir = os.path.splitext(output_path)[0] + "-images"
    for index, slide in enumerate(prs.slides):
        slide_data = extract_slide_data(slide, index, image_dir)
        slides_data.append(slide_data)
        title_preview = slide_data["title"][:50] if slide_data["title"] else "(no title)"
        print("    Slide {}: {} [{}]".format(index + 1, title_preview, slide_data["layout"]))

    result = {
        "source_file": os.path.basename(pptx_path),
        "slide_count": len(slides_data),
        "theme": theme,
        "slides": slides_data,
    }

    # Ensure output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print("  Output written: {}".format(output_path))
    print("  Total slides: {}".format(len(slides_data)))
    print("  Total images: {}".format(sum(len(s["images"]) for s in slides_data)))
    print("  Total notes: {}".format(sum(1 for s in slides_data if s["notes"])))


def main():
    parser = argparse.ArgumentParser(
        description="Import a .pptx file and convert to DeckMason JSON format."
    )
    parser.add_argument("input", help="Path to the .pptx file to import")
    parser.add_argument(
        "--output", "-o",
        help="Output JSON path (default: the input name with .json)"
    )
    args = parser.parse_args()

    import_pptx(args.input, args.output or os.path.splitext(args.input)[0] + ".json")


if __name__ == "__main__":
    main()
