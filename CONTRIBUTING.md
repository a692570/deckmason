# Contributing

The best contribution is a deck that the skill made badly, with the prompt you used. Open an issue with the contact sheet from `scripts/deck.py shots` and the direction sheet if there is one.

## Changing the guidance

- Say which bad result the change prevents, and show a deck made before and after it.
- Try it with a small model as well as a large one. If a small model misreads a line, the line is the problem.
- Replace text where you can. The skill works because an agent can read all of it.
- Do not add themes, palettes, or starter layouts. They bring back the sameness this version removed.
- Choose examples that cannot be copied into someone's deck. In one trial, a model used the colours from an example sentence.

## Changing the scripts

- Add a test in `tests/test_scripts.py` and run `python3 -m unittest discover tests`.
- `deckmason-cli.js` uses only the Node standard library. The Python scripts use Playwright, python-pptx, and Pillow.
- Open exported PowerPoint files in a real application. Some faults only show up there.

## Adding an example deck

There is room for a few, so a new one has to show something the others do not. It needs:

- a subject, idea, typeface, and layout unlike the existing decks
- checkable facts, with sources in the speaker notes
- fonts and pictures that may be redistributed, credited in the README
- a clean result from `scripts/deck.py check`

## Writing

Use plain words and short sentences. Do not use long dashes, slogans, or company names that readers would take as endorsements.

Contributions are under the MIT licence.
