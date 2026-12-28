#!/usr/bin/env node
// DeckMason command line. Node standard library only. The deck commands run the Python scripts next to this file.

const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawnSync } = require("child_process");

const ROOT = path.dirname(__dirname);
const SHIPPED = ["SKILL.md", "AGENTS.md", "README.md", "LICENSE", "package.json", "references", "templates", "scripts", "examples"];
// Files that version 0.1 installed. They contradict the current skill, so an update removes them.
const RETIRED = [
  "STYLE_PRESETS.md", "MAINTAINER.md", "demo", "scripts/preview_themes.py", "scripts/pptx_export.py",
  ...["phase0-brief", "phase1-structure", "phase2-outline", "phase3-html", "phase4-images", "phase5-polish", "phase6-export",
    "specialized-modes", "quality-guardrails", "animation-patterns"].map((f) => `references/${f}.md`),
  ...["deep-space-keynote-vision", "paper-ink-editorial-essay", "swiss-modern-design-talk"].map((f) => `examples/${f}.html`),
];

const HELP = `deckmason init [folder]       Install the skill (default: ~/.claude/skills/deckmason)
deckmason new <deck.html>     Start a deck from the blank template
deckmason shots <deck.html>   One PNG per slide and a contact sheet
deckmason check <deck.html>   Measure clipping, overlap, size, and contrast
deckmason inline <deck.html>  Put fonts and images inside the file
deckmason pdf <deck.html>     Export a PDF
deckmason pptx <deck.html>    Export PowerPoint (add --editable for text boxes, saved as <deck>-editable.pptx)
deckmason import <old.pptx>   Read a PowerPoint file into JSON

Everything except init and new needs Python 3 and three packages. Set up once:
  python3 -m venv ~/.deckmason
  source ~/.deckmason/bin/activate     (again in each new terminal)
  pip install playwright python-pptx pillow`;

function fail(message) {
  console.error(message);
  process.exit(1);
}

function init(folder) {
  const dest = path.resolve(folder || path.join(os.homedir(), ".claude", "skills", "deckmason"));
  const skill = path.join(dest, "SKILL.md");
  if (fs.existsSync(skill) && !fs.readFileSync(skill, "utf8").includes("DeckMason")) {
    fail(`${dest} already holds a different skill. Choose another folder.`);
  }
  if (fs.existsSync(skill)) {
    for (const old of RETIRED) fs.rmSync(path.join(dest, old), { recursive: true, force: true });
  }
  for (const item of SHIPPED) fs.cpSync(path.join(ROOT, item), path.join(dest, item), { recursive: true });
  console.log(`Installed in ${dest}\nAsk your agent: "Make a deck about [subject] for [audience]. Follow ${skill}"`);
}

function create(file) {
  if (!file) fail("Give the new deck a name: deckmason new talk.html");
  if (fs.existsSync(file)) fail(`${file} already exists.`);
  fs.copyFileSync(path.join(ROOT, "templates", "deck.html"), file);
  console.log(`Created ${file}`);
}

function python(script, args) {
  for (const command of ["python3", "python"]) {
    const run = spawnSync(command, [path.join(__dirname, script), ...args], { stdio: "inherit" });
    if (!run.error) process.exit(run.status === null ? 1 : run.status);
  }
  fail("Python 3 is needed for this command.");
}

const [command, ...args] = process.argv.slice(2);
if (!command || ["help", "--help", "-h"].includes(command)) console.log(HELP);
else if (command === "init") init(args[0]);
else if (command === "new") create(args[0]);
else if (command === "import") python("pptx_import.py", args);
else if (["shots", "check", "inline", "pdf", "pptx"].includes(command)) python("deck.py", [command, ...args]);
else fail(`Unknown command: ${command}\n\n${HELP}`);
