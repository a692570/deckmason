# DeckMason

A skill that makes your coding agent design slides around their subject.

DeckMason is a free skill for coding agents like Claude Code. Tell it what your deck is about and who's going to see it. It finds an idea that fits only your subject, and designs every slide around it.

You get one HTML file with speaker notes, and it works offline. You can also export it as a PDF or a PowerPoint file (beta).

[See the example decks](https://a692570.github.io/deckmason/)

Made by [Abhishek Sharma](https://abhisheksharma.si/).

## Examples

Open one and use the arrow keys to move through it. Press N for the speaker notes.

### Stop making people change passwords every 90 days

[Open the deck](https://a692570.github.io/deckmason/examples/passwords.html). A pitch to a leadership team. One password runs through the whole deck. On every slide it changes the way people really change them, so by the third slide you can guess the next one. So can a hacker.

![Eight slides in orange, blue, green, and yellow, with passwords such as Autumn2024! set very large](assets/passwords.webp)

### How a bee tells the others where to go

[Open the deck](https://a692570.github.io/deckmason/examples/bees.html). A talk for a school or a museum. Bees dance to tell each other where the food is. The angle gives the direction, and the length of the dance gives the distance. The slides are drawn the same way, with the hive in yellow and the world outside in green.

![Nine slides in yellow and green, with thick wavy lines at different angles](assets/bees.webp)

### Apollo 11's computer ran out of time five times on the way down

[Open the deck](https://a692570.github.io/deckmason/examples/apollo.html). A talk for engineers. The crew got five computer alarms on the way down and landed anyway. The Moon is drawn at its true distance, so it keeps rising until it fills the slide.

![Eight slides where a gray lunar surface rises from the bottom edge to fill the frame](assets/apollo.webp)

## Install

```bash
npx github:a692570/deckmason init
```

This puts the skill in `~/.claude/skills/deckmason`, where Claude Code looks for it. If you use another agent, or want it inside a project, add a folder name:

```bash
npx github:a692570/deckmason init ./deckmason
```

You can also clone this repository and point your agent at `SKILL.md`.

For checking and exporting, you need Python 3 and a browser. Set up a virtual environment once. Homebrew and many Linux versions of Python refuse a plain `pip install`.

```bash
python3 -m venv ~/.deckmason
source ~/.deckmason/bin/activate
pip install playwright python-pptx pillow
playwright install chromium   # skip this if you have Chrome or Edge
```

Run `source ~/.deckmason/bin/activate` again in each new terminal, or use `~/.deckmason/bin/python` in place of `python3`. On Windows, the activate command is `%USERPROFILE%\.deckmason\Scripts\activate`.

You don't need an account or an API key for DeckMason. It's made for Claude Code, and it should also work with any agent that can read files and run commands.

## Use

Tell your agent what the deck is about and who's going to see it:

- "Make a 10-slide deck asking our trustees to stop accepting furniture. Here are last year's figures."
- "Turn these notes into a 15-minute talk for engineers."
- "Rebuild `old-deck.pptx`. Keep every number."
- "Make a deck about our launch using the fonts and colors from our website."

It shows you the outline and the idea before it builds. That's the best time to push back.

## Commands

Your agent runs these, and you can run them yourself.

| Command | What it does |
|---|---|
| `python3 scripts/deck.py shots deck.html` | Saves a PNG of each slide and a contact sheet |
| `python3 scripts/deck.py check deck.html` | Opens the deck in a browser and reports text that is clipped, overlapping, too small, or too faint, layouts that repeat, plain backgrounds with no reason given, and slides that vanish without JavaScript |
| `python3 scripts/deck.py inline deck.html` | Puts web fonts and pictures inside the file |
| `python3 scripts/deck.py pdf deck.html` | Makes a PDF with one page per slide |
| `python3 scripts/deck.py pptx deck.html` | Makes `deck.pptx`, with an exact picture of each slide, plus notes |
| `python3 scripts/deck.py pptx deck.html --editable` | Makes `deck-editable.pptx`, with real text boxes over a picture |
| `python3 scripts/pptx_import.py old.pptx` | Reads text, tables, pictures, notes, and theme colors into JSON |

## Limits

- PowerPoint export is in beta. It hasn't been tested in PowerPoint, Keynote, or Google Slides yet.
- The checker can't tell you if a deck is any good, and it won't notice text running into a drawing. You still have to look.
- In the editable PowerPoint version, rotated text, text inside drawings, and shapes stay in the background picture. The deck's fonts must be installed on the computer that opens it.
- PDF and PowerPoint files have no motion.
- It can't import charts or SmartArt. It tells you what it skipped.
- A stronger model makes a better deck. Smaller ones tend to play it safe with the layout.

## What is in here

| Path | Contents |
|---|---|
| `SKILL.md` | The steps, in order. Start here |
| `references/` | Story, direction, build, and export, each read when its step comes up |
| `templates/deck.html` | The canvas, navigation, notes, and print styles, with no visual style |
| `scripts/` | The commands above |
| `examples/` | The three decks |
| `tests/` | `python3 -m unittest discover tests` |

Want to help? [CONTRIBUTING.md](CONTRIBUTING.md) says what's useful now.

## License and credits

DeckMason is under the [MIT license](LICENSE).

The example decks contain parts of three typefaces under the SIL Open Font License 1.1: [Martian Mono](https://github.com/evilmartians/mono), [Grandstander](https://github.com/Etcetera-Type-Co/Grandstander), and [Jost](https://github.com/indestructible-type/Jost). The lunar surface is NASA photograph [AS11-37-5437](https://images.nasa.gov/details/as11-37-5437), printed as dots. NASA does not endorse this project. The portrait of Abhishek on the landing page is not covered by the license.
