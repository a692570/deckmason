# Export and import

Commands for PDF, PowerPoint, offline HTML, and for starting from an existing PowerPoint file or brand.

## Set up once

```bash
pip install playwright python-pptx pillow
playwright install chromium     # skip this if Chrome or Edge is installed
```

## Export

```bash
python3 scripts/deck.py inline deck.html -o final.html   # fonts and pictures inside one file
python3 scripts/deck.py pdf final.html                   # one 16:9 page per slide
python3 scripts/deck.py pptx final.html                  # exact pictures, with speaker notes
python3 scripts/deck.py pptx final.html --editable       # real text boxes over a picture
```

Run `inline` first. It needs the internet to fetch Google Fonts or Fontshare, and the result does not. Keep the original file for editing.

Choose the PowerPoint version with the user:

- **Exact** looks the same everywhere. The text cannot be edited.
- **Editable** has text boxes in the right places. Rotated text, text inside SVG, and shapes stay in the background picture. Anyone who opens it needs the fonts installed, or their computer will use others and lines may change length.

Neither keeps motion. Say so.

Open the PDF and at least two slides of the PowerPoint file before you hand them over.

## Start from a PowerPoint file

```bash
python3 scripts/pptx_import.py old.pptx -o old.json
```

This writes the text, tables, notes, theme colours, and theme fonts to `old.json`, and saves the pictures in `old-images/`. It prints a warning for anything it could not read, such as charts. Open the original to see those.

Treat the result as source material. Ask whether the user wants the same slides in a better form or the argument rebuilt. Then start from step 1 of `SKILL.md`. Keep every fact and note unless they agree to drop it.

## Start from a brand

- From a PowerPoint file: use `theme.colors` and `theme.fonts` in the imported JSON.
- From a website: read its CSS for font families and colours, and look at the page. Note which colour does which job.
- From a PDF: read the pages on colour and type.

Check that you may use the fonts. Give the brand's colours meanings in this deck, as in the direction step, and check their contrast.
