# DeckMason

A skill that makes your coding agent design slides around their subject.

Ask a coding agent for slides and you usually get the same deck: a title on the left, three cards, and one giant number. DeckMason used to have 31 themes, and the decks still looked alike. So I deleted the themes.

Now your agent has to find an idea in your subject before it picks a color or a font. If the idea would work just as well for something else, it has to find another one. Then it builds the slides, looks at them, and fixes what's broken.

You get one HTML file with speaker notes, and it works offline. It can make a PDF or a PowerPoint file too.

[See the example decks](https://a692570.github.io/deckmason/)

## Examples

An agent made all three with this skill. The sources are in the speaker notes. Press N to see them.

### Stop making people change passwords every 90 days

[Open the deck](https://a692570.github.io/deckmason/examples/passwords.html). It asks a leadership team for a decision, and there's nothing to photograph, so it follows one password. The password comes back on every slide with the small change people make when it expires. By the third slide you can guess the next one. So can a hacker.

![Eight slides in orange, blue, green, and yellow, with passwords such as Autumn2024! set very large](assets/passwords.webp)

### How a bee tells the others where to go

[Open the deck](https://a692570.github.io/deckmason/examples/bees.html). Bees dance to tell each other where the food is. The angle gives the direction, and the length of the dance gives the distance. The slides are drawn the same way. Yellow is inside the hive and green is outside.

![Nine slides in yellow and green, with thick wavy lines at different angles](assets/bees.webp)

### Apollo 11's computer ran out of time five times on the way down

[Open the deck](https://a692570.github.io/deckmason/examples/apollo.html). The crew got five computer alarms on the way down and landed anyway. This is a talk for engineers about why that worked. The Moon is drawn at its true distance, so it keeps rising until it fills the slide.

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

For checking and exporting, you need Python 3 and a browser:

```bash
pip install playwright python-pptx pillow
playwright install chromium   # skip this if you have Chrome or Edge
```

You don't need an account or an API key for DeckMason. It's been tested with Claude Code. It's plain Markdown and Python, so any agent that can read files and run commands should manage.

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
| `python3 scripts/deck.py pptx deck.html` | Makes a PowerPoint file with an exact picture of each slide, plus notes |
| `python3 scripts/deck.py pptx deck.html --editable` | Makes a PowerPoint file with real text boxes over a picture |
| `python3 scripts/pptx_import.py old.pptx` | Reads text, tables, pictures, notes, and theme colors into JSON |

## Limits

- Exported files haven't been tested in PowerPoint, Keynote, or Google Slides yet.
- The checker can't tell you if a deck is any good, and it won't notice text running into a drawing. You still have to look.
- In the editable PowerPoint version, rotated text, text inside drawings, and shapes stay in the background picture. The deck's fonts must be installed on the computer that opens it.
- PDF and PowerPoint files have no motion.
- It can't import charts or SmartArt. It tells you what it skipped.
- A stronger model makes a better deck. In our trials a small one found good ideas and laid them out timidly.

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

The example decks contain parts of three typefaces under the SIL Open Font License 1.1: [Martian Mono](https://github.com/evilmartians/mono), [Grandstander](https://github.com/Etcetera-Type-Co/Grandstander), and [Jost](https://github.com/indestructible-type/Jost). The lunar surface is NASA photograph [AS11-37-5437](https://images.nasa.gov/details/as11-37-5437), printed as dots. NASA does not endorse this project.
