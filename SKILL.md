---
name: deckmason
description: Make a presentation as a single HTML file, with PDF and PowerPoint export. Use when the user asks for slides, a deck, a pitch, a talk, a keynote, or wants notes, a document, or a .pptx turned into a presentation.
---

# DeckMason

You will make a slide deck that looks as if it was designed for this one subject.

There are no themes to choose from. Decks picked from a theme list look alike: the same left-aligned title, three bullets, one giant number, and a button, in different colours. What makes a deck look designed is an idea that only its subject could have. Step 3 is how you find one. Do not skip it, and do not start with colours or fonts.

Work through the steps in order. Read each reference when you reach its step.

## 1. Brief

Write these down in a few lines. Take what the user told you, look up what you can, and ask only about what would change the deck. Put your questions in one message.

- Who is watching, what they already believe, and what they should do or think afterwards.
- Is it presented live, read alone, or both? Live decks carry less text. Decks read alone must make sense without a speaker.
- How long is it? Assume about one slide a minute if nobody says.
- What material is real: documents, data, quotes, photos, a brand. If they gave you a `.pptx` or a brand, see `references/export.md` for import.

If the user has a brand, use its fonts and colours. You still need step 3. A brand tells you the materials, and it does not tell you the idea.

## 2. Story

Read `references/story.md`. Write the outline as a list of sentences, one per slide, so that reading only the list makes the argument. Collect the facts and quotes with their sources now, because step 3 draws on them.

## 3. Direction

Read `references/direction.md` and do the whole exercise. You finish with a direction sheet: the idea, what it does on each slide, where it sits and how much it fills, the typeface, what each colour means, and where the big moment is.

Show the user the direction sheet and the outline together, and wait for a reply if they are there to give one. If they are not, write what you assumed at the end of the direction sheet, go on, and repeat it when you hand over.

## 4. Build

Read `references/build.md`. Copy `templates/deck.html`, which has the canvas, navigation, notes, and print styles, and no styling.

Build three slides first: the opening, the one with the most content, and the one with the big moment. Look at them as pictures. If the idea is weak in these three, go back to step 3 now. Changing the colours will not save it.

Then build the rest.

## 5. Look

```bash
python3 scripts/deck.py shots deck.html    # one PNG per slide and sheet.png, in deck-shots/ beside the deck
python3 scripts/deck.py check deck.html    # measures clipping, overlap, size, contrast, sameness
```

`scripts/` is in this skill's folder. Your deck can be anywhere, so use full paths if you need to.

Fix every failure from `check`, and fix or explain everything it lists under LOOK AT. It cannot see text running into shapes, so look for that yourself. Then open `sheet.png` and every slide at full size, and answer these in writing:

1. Cover the words. Could you still guess the subject? Does the idea fill the slide, or sit in a corner of it?
2. On each slide, what do you see first? Is it the point of the slide?
3. Could you tell any two slides apart from across a room?
4. Does every group have a plain label, and does every item say what it is?
5. Which slide is weakest? Fix it, or cut it.

Fix, take new pictures, and look again. Two rounds is normal. A deck you have not looked at is not finished.

## 6. Hand over

Read `references/export.md` for PDF, PowerPoint, and a version that works offline. Tell the user where the files are, how to present (arrow keys, N for notes, F for full screen), which facts you checked and where, and anything you could not check.

## Always

- Never invent a number, quote, customer, or story. If a fact is missing, ask for it or leave it out.
- One idea per slide. If it does not fit, make two slides.
- Nothing smaller than 24px on the 1920 by 1080 canvas.
- Every slide must be complete as a still picture.
