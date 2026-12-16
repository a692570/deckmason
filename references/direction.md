# Direction

How to find a visual idea that belongs to one subject, test it, and write it down. Do this before choosing a colour or a font. It takes ten minutes and decides whether the deck looks designed.

## A. Collect raw material

Go through your sources and fill in this table with specific things from this subject. Aim for at least twelve entries. "Security" is not an entry. "A password with one character changed" is. You may use general knowledge to fill the table. Only checked facts go on slides.

| Look for | Ask | Example, from a deck about bees |
|---|---|---|
| Objects | What would be on the table if you visited? | Comb, a glass-sided hive, numbered bees |
| Marks | What do people in this field write, print, stamp, or draw? | Dance diagrams with an angle marked |
| Measures | What is counted, and in what unit? What is the scale from smallest to largest? | Seconds of waggling, metres to the food |
| Places | Where does it happen? What is the light like? What is the surface? | Inside the dark hive, then the open field |
| Behaviour | What does it do? Does it rise, repeat, shrink, split, turn, run out? | A dancer turns the sun's direction into an angle |
| Words | What have people really said about it? Copy the lines exactly, with the source. | "danced confusedly in all directions" |

For an abstract subject, such as a policy, a budget, or a process, the best material is usually in Behaviour and Words. Ask what happens to a person or a thing, again and again, because of it.

## B. Write three ideas

Write each one as a sentence in this form:

> On every slide, **[a thing from the table]** **[does something]**, because in this subject **[the same thing really happens]**.

The verb matters most. An idea that only says what the deck looks like ("looks like a blueprint", "has a space theme") is a costume. An idea that does something gives each slide its own layout, because the thing is in a different state each time.

- Costume: a deck about a moon landing with stars and a dark background.
- Idea: on every slide the moon's surface is as high as it really was at that moment, so the ground rises until it fills the last slide.

Your three ideas must come from three different rows of the table. For each one, describe the main shapes on three different slides. If the three descriptions are the same, the idea does nothing.

## C. Test them

Drop an idea if it fails any of these.

1. **Swap.** Replace the subject with a different one. If the idea still works, it belongs to neither.
2. **States.** Write down what the idea looks like on each slide in your outline. You need at least four clearly different states. In a deck of seven slides or fewer, every slide needs its own. If the shape is identical on two slides, that is one state, whatever sits beside it. "Same as before" on more than a third of the slides is a fail.
3. **Work.** Say what the viewer learns from it without reading. It should show an amount, a position, a change, or a cause.
4. **Reach.** Can you build it well with type, flat shapes, simple drawn geometry, real data, or pictures you may use? If it needs an illustration you cannot make, find another way to show it.
5. **First thought.** Write down what most people would do for this subject. If your idea is that, keep looking.

Choose the one that explains the most. If two are close, choose the simpler one.

If nothing passes, use the words. Take the strongest true sentence in your material and let the size, position, and cropping of the type act it out. That is still a direction, and it needs the same states test.

## D. Choose the type

Use one family. Set it large and heavy, and use weight, width, and size for contrast. Add a second family only if the content has two voices, such as code and speech.

Pick it by asking where this subject's words normally appear: on a form, a sign, an instrument, a ticket, a terminal, a children's book. Look for an open-licence face with that character, then set your longest real headline in two or three candidates and look at them. Google Fonts and Fontshare both have searchable lists. Check the licence, and check that the face has every character you need.

Some places to start, all on Google Fonts under open licences. They are starting points, so look beyond them:

| Where the words would appear | Faces |
|---|---|
| Road and trail signs, wayfinding | Overpass, National Park, Barlow Condensed |
| Posters and sports | Anton, Big Shoulders, Saira Condensed |
| Food, packaging, shopfronts | Caprasimo, Chango, Bagel Fat One |
| Forms, notices, public information | Public Sans, Libre Franklin, Atkinson Hyperlegible Next |
| Mid-century science and engineering | Jost, League Spartan |
| Newspapers and old books | Abril Fatface, Old Standard TT, Bodoni Moda |
| Handmade, playful, for children | Grandstander, Rubik |
| Typed or entered into a machine | Martian Mono, Courier Prime |

Monospace is a habit too. Use it only when the subject's words are really typed, coded, or lined up in columns.

Do not take the first font that comes to mind. If you would have used it for the last deck too, it is a habit.

## E. Give colours meanings

Write a sentence for each colour: "**[colour]** means **[kind of thing]**". For example, who is speaking, which season it is, or whether we are inside or outside. Use between two and five. A colour that does not complete the sentence is not needed. This includes the background: if you are about to write "the ground is off-white and means nothing", give the ground a meaning. Every time that kind of thing appears, it has that colour, and nothing else does.

Let colours fill large flat areas, including the whole slide. White, cream, grey, charcoal, and black are the timid backgrounds. Use one for most of the deck only if the subject is really that colour, as the sky is above the Moon. Otherwise the main background has a clear hue. Take colours from the subject's real materials and make them stronger than life, the way a poster would. A faded ticket stub can become a full field of pink. Check the contrast: 4.5 to 1 for text, 3 to 1 for text of 32px and up.

People who are colour-blind must be able to follow it too, so pair each colour with a label or a position.

## F. Plan the layouts

Write one line per slide that says where the idea is, how much of the slide it fills, and where the heading goes. For example: "3: ground fills the bottom two thirds, heading inside it" or "4: line crosses from the lower left, heading above it".

- The idea fills at least half of most slides, counting everything that changes shape or colour because of it. If it would fit in a box in the corner, it is an illustration and not a direction. Make it bigger until it runs off an edge. A slide where the amount is meant to be small can break this rule.
- The heading is in at least three different places across the deck, because it goes wherever the idea leaves room. `deck.py check` fails a deck that keeps it in one place.
- The background colour or the amount of it changes when the meaning changes.

## G. Place the big moment

Choose one slide where the idea pays off, and spend your effort there. The others should be quieter so that it stands out. If the deck has motion, most of it belongs here.

## H. Write the direction sheet

```
Subject and audience:
Idea: On every slide, ... because ...
States: 1 ... 2 ... 3 ... (one phrase per slide)
Layouts: 1 ... 2 ... 3 ... (where the idea is, how much it fills, where the heading goes)
Type: family, weights, and why this subject
Colours: X means ... / Y means ... / text is ...
Big moment: slide N, what happens
Asset problem and how the style uses it: (for example, photos too small, so print them as dots)
We will not: (three things this deck could easily fall into)
Assumed: (anything you decided because nobody was there to ask)
```

## Signs that a deck was not designed

Each of these is a habit, and people now read them as machine-made. Use one only when the subject gives you a reason you can say out loud.

- Cream paper with a serif and a terracotta accent. Near-black with one bright accent. Purple or blue gradients.
- Rows of rounded cards with soft shadows, or cards with a coloured left edge.
- Small spaced capital labels above headings. Numbering things that are not a sequence.
- One coloured word in a headline. Dots or arrows used as decoration.
- A giant number with a caption, when the number is not the point.
- The same layout on every slide with different words in it.
- Removing all of that and putting nothing in its place. An empty slide with a small heading is also a default.

## Three worked examples

These are the decks in `examples/`. Read them for how the idea drives the layout. Do not reuse their ideas, fonts, or colours.

**Stop making people change passwords every 90 days** (a decision for company leaders). The subject has no picture. From Behaviour: people change one character and carry on. Idea: on every slide the same password appears again, changed the way people change it, so the audience can guess the next one. Guessing it is the argument. Colours are seasons, because 90 days is a season.

**How a bee tells the others where to go** (a school or museum talk). From Behaviour: a bee turns the direction of the food into an angle on the comb. Idea: on every slide a line leaves the hive at the angle being described. Yellow means inside the hive, green means outside in the field.

**The computer that kept landing** (a talk for engineers). From Measures: altitude. Idea: the ground is drawn at its true height for that moment in the landing, so it rises through the deck. Colours say who is speaking: the crew, Houston, or the computer.
