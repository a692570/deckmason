# DeckMason

A skill that makes your coding agent design slides around their subject.

Ask an agent for a deck and you usually get the same one: a title on the left, three cards, a giant number, and a button. DeckMason gives the agent a different job. Before it picks a colour or a font, it has to find an idea in your material that would make no sense in anyone else's deck. Then it builds the slides, takes pictures of them, measures them, and fixes what it finds.

You get one HTML file that works offline, with speaker notes. It can also export PDF and PowerPoint.

[See the example decks](https://a692570.github.io/deckmason/)

## Examples

An agent made each of these by following the skill. The speaker notes list a source for the facts. Press N in a deck to read them.

### Stop making people change passwords every 90 days

[Open the deck](https://a692570.github.io/deckmason/examples/passwords.html). It is a decision for a leadership team, about a subject with nothing to photograph. The same example password comes back on every slide, changed the way people change them, so the audience can guess the next one. Each slide is 90 days after the last, and the colour is the season.

![Eight slides in orange, blue, green, and yellow, with passwords such as Autumn2024! set very large](assets/passwords.webp)

### How a bee tells the others where to go

[Open the deck](https://a692570.github.io/deckmason/examples/bees.html). It is a talk for a school or a museum. A line leaves the hive at the angle being described, because a dancing bee turns a direction into an angle. Yellow is inside the hive and green is outside.

![Nine slides in yellow and green, with thick wavy lines at different angles](assets/bees.webp)

### Apollo 11's computer ran out of time five times on the way down

[Open the deck](https://a692570.github.io/deckmason/examples/apollo.html). It is a talk for engineers. The Moon is drawn at its true distance at each moment of the landing, so the ground rises until it fills the slide. Colours show who is speaking.

![Eight slides where a grey lunar surface rises from the bottom edge to fill the frame](assets/apollo.webp)

## Install

```bash
npx github:a692570/deckmason init
```

This copies the skill to `~/.claude/skills/deckmason`, where Claude Code finds it. For another agent, or to keep it in a project, add a folder:

```bash
npx github:a692570/deckmason init ./deckmason
```

You can also clone this repository and point your agent at `SKILL.md`.

For checking and exporting, you need Python 3 and a browser:

```bash
pip install playwright python-pptx pillow
playwright install chromium   # skip this if you have Chrome or Edge
```

DeckMason needs no account or API key of its own. It has been tested with Claude Code. It is plain Markdown and Python, so any agent that can read files and run commands should be able to follow it.

## Use

Tell your agent the subject and who will be watching:

- "Make a 10-slide deck asking our trustees to stop accepting furniture. Here are last year's figures."
- "Turn these notes into a 15-minute talk for engineers."
- "Rebuild `old-deck.pptx`. Keep every number."
- "Make a deck about our launch using the fonts and colours from our website."

It will show you the outline and the idea before it builds. That is the best moment to push back.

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
| `python3 scripts/pptx_import.py old.pptx` | Reads text, tables, pictures, notes, and theme colours into JSON |

## Limits

- The checker measures. It cannot tell you whether a deck is good, and it does not notice text running into a drawing. Someone has to look.
- In the editable PowerPoint version, rotated text, text inside drawings, and shapes stay in the background picture. The deck's fonts must be installed on the computer that opens it.
- PDF and PowerPoint files have no motion.
- Import cannot read charts or SmartArt. It tells you what it skipped.
- A stronger model has better ideas. In our trials a small model found usable ideas and laid them out less boldly.

## What is in here

| Path | Contents |
|---|---|
| `SKILL.md` | The steps, in order. Start here |
| `references/` | Story, direction, build, and export, each read when its step comes up |
| `templates/deck.html` | The canvas, navigation, notes, and print styles, with no visual style |
| `scripts/` | The commands above |
| `examples/` | The three decks |
| `tests/` | `python3 -m unittest discover tests` |

Version 0.1 had 31 themes, which are gone because decks made from them looked alike. [CONTRIBUTING.md](CONTRIBUTING.md) explains what would help now.

## Licence and credits

DeckMason is under the [MIT licence](LICENSE).

The example decks contain parts of three typefaces under the SIL Open Font License 1.1: [Martian Mono](https://github.com/evilmartians/mono), [Grandstander](https://github.com/Etcetera-Type-Co/Grandstander), and [Jost](https://github.com/indestructible-type/Jost). The lunar surface is NASA photograph [AS11-37-5437](https://images.nasa.gov/details/as11-37-5437), printed as dots. NASA does not endorse this project.
