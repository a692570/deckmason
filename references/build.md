# Build

How to turn the direction sheet into slides. Start by copying `templates/deck.html`.

## The template

- Each slide is `<section class="slide" aria-label="Short name">` with its notes in `<aside class="notes">`.
- The canvas is 1920 by 1080 CSS pixels. A script scales it to fit any window. Position and size everything in px. Never use vw, vh, or `clamp()` inside a slide, because the canvas is already scaled.
- Arrow keys, space, swipe, N for notes, and F for full screen already work. So do printing and reading without JavaScript. Leave the canvas block and the script alone.
- Put the deck's own CSS in section 4 of the style block. Link a web font in the head. `deck.py inline` will put it inside the file later, so ignore the internet warning from `check` until then.

## Lay out each slide from its content

Take the state of the idea for this slide from your direction sheet, and place that first. It decides where the empty space is, and the text goes there. If you place the heading top left out of habit and then look for somewhere to put the idea, every slide will have the same layout.

Use the whole canvas. Let shapes and large type run off the edges on purpose. Keep text that must be read at least 80px from the edges.

Absolute positioning is fine here, because the canvas never changes size. Use grid for tables and lists.

## Sizes

| Text | px on the canvas |
|---|---|
| Headline | 96 to 260. If it does not fit, cut words, not size |
| Supporting sentence | 40 to 64 |
| Labels, table cells, chart labels | 28 to 40 |
| Credits and sources | 24 to 28 |

Set tight line height on big type (0.9 to 1.05) and looser on sentences (1.3 to 1.45). Break headlines where a person would pause. Keep sentences under about 60 characters a line.

Before you write a full slide, add up the heights: lines times size times line height, plus gaps. If it is more than 920px, split the slide.

## Make it clear

- The first thing people see should be the point of the slide.
- Give every group a plain label, and make every item say what it is.
- Keep a colour's meaning the same on every slide, and label it the first time it appears.
- If something is an example, say so on the slide.

## Pictures

- Real photographs, documents, and data beat decoration. Use only what you have the right to use, and credit it. NASA photographs, museum open-access collections, and Wikimedia Commons are good places to look. Check the terms of each file.
- If a picture is small, dark, or inconsistent with the others, treat them all the same way: print them as dots, reduce them to one ink, or crop to the part that matters. Then the weakness becomes the style.
- Draw simple geometry in SVG: lines, arcs, plots, diagrams, maps from real coordinates. Do not draw people, animals, or objects from memory in SVG unless they are very simple and you have checked how they look.
- Do not put a stand-in box where a picture should be. Ask for the picture or change the slide.

## Motion

Leave it out unless it explains something: where a thing came from, what changed, how fast it goes. Never fade text in for effect.

- Build the finished slide first, then animate from another state using `animation: ... backwards`. The slide is then complete in print, in PowerPoint, and for people who have turned motion off.
- Use the `.motion .slide.active:not(.seen)` prefix shown in the template. It respects reduced motion and stops repeats when you go back.
- Give one slide the big movement. Keep everything else under half a second.
- If you draw on a canvas element, stop drawing when nothing moves.

## Accessibility

- Text needs contrast of 4.5 to 1, or 3 to 1 from 32px.
- Pictures that carry information need alt text. Mark shapes that only decorate with `aria-hidden="true"`.
- Put headings in `h1` or `h2`, and never let colour alone carry the meaning.
