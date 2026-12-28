# Export and import

Commands for PDF, PowerPoint, offline HTML, and for starting from an existing PowerPoint file or brand.

## Set up once

```bash
python3 -m venv ~/.deckmason
~/.deckmason/bin/pip install playwright python-pptx pillow
~/.deckmason/bin/playwright install chromium     # skip this if Chrome or Edge is installed
source ~/.deckmason/bin/activate                 # lets python3 find the packages in this terminal
```

If each of your commands runs in a new shell, the last line does not carry over. Use `~/.deckmason/bin/python` in place of `python3` in every command for this skill. On Windows, the programs are in `.deckmason\Scripts` instead of `.deckmason/bin`.

## Export

```bash
python3 scripts/deck.py inline deck.html -o final.html   # fonts and pictures inside one file
python3 scripts/deck.py pdf final.html                   # one 16:9 page per slide
python3 scripts/deck.py pptx final.html                  # final.pptx: exact pictures, with speaker notes
python3 scripts/deck.py pptx final.html --editable       # final-editable.pptx: real text boxes over a picture
```

Run `inline` first. It needs the internet to fetch Google Fonts or Fontshare, and the result does not. Keep the original file for editing. Use `-o` on any export to choose the file name.

Choose the PowerPoint version with the user:

- **Exact** looks the same everywhere. The text cannot be edited.
- **Editable** has text boxes in the right places. Rotated text, text inside SVG, and shapes stay in the background picture. Anyone who opens it needs the fonts installed, or their computer will use others and lines may change length.

Neither keeps motion. Say so.

Open the PDF and at least two slides of the PowerPoint file before you hand them over.

## Start from a PowerPoint file

```bash
python3 scripts/pptx_import.py old.pptx -o old.json
```

This writes the text, tables, notes, theme colors, and theme fonts to `old.json`, and saves the pictures in `old-images/`. It prints a warning for anything it could not read, such as charts. Open the original to see those.

Treat the result as source material. Ask whether the user wants the same slides in a better form or the argument rebuilt. Then start from step 1 of `SKILL.md`. Keep every fact and note unless they agree to drop it.

## Start from a brand

- From a PowerPoint file: use `theme.colors` and `theme.fonts` in the imported JSON.
- From a website: read its CSS for font families and colors, and look at the page. Note which color does which job.
- From a PDF: read the pages on color and type.

Check that you may use the fonts. Give the brand's colors meanings in this deck, as in the direction step, and check their contrast.
