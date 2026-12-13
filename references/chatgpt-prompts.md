# The exact image prompts behind the paper desks and cutouts

These are the prompts used for the example paper video: eight desk photos and four sheets of objects,
all made with ChatGPT's built-in image generation (through the Codex CLI on a ChatGPT plan, so no
per-image credits). The skill then cuts the objects out and animates everything in code.

You do not need any of this: without `--desks` and `--cutouts` the skill draws its own desks in code.
Use these when you want real-looking desks and props.

## How to use them

1. Paste one prompt into ChatGPT (or Codex, see the end of this page). One image per prompt.
2. Save the desk photos into one folder (for example `my_desks/`) and the object sheets into another
   (for example `my_cutouts/`).
3. Make the video with both folders:

```
python scripts/make.py paper/first-video --photo me.jpg --open me_open.jpg --take my_voice.m4a --desks my_desks --cutouts my_cutouts
```

`cutouts.py` removes the white background, splits a sheet into one cutout per object and adds a thin
white cut line, like scissors leave. Look at `JOB/assets/cutout_*.png` before you render.

## Desks (one image each)

The template. Replace `SURFACE` with one line from the list below.

```
A real photograph, shot straight down from directly overhead (flat lay, 90 degree top-down), portrait orientation 2:3, of SURFACE. The surface fills the whole frame edge to edge. The middle 80 percent of the frame is completely empty: no objects, no text, no hands, no logos. Lit by one warm desk lamp from the upper left, so there is a soft bright pool upper left falling off to gentle shadow lower right. Natural photographic texture, slight lens vignette, shallow real-world imperfections, shot on a 50mm lens, sharp focus across the whole surface. It must look like a photo of a real craft desk, not an illustration and not a 3D render.
```

The eight surfaces:

- `a green self-healing cutting mat with a fine white measurement grid, a few light knife scuffs`
- `a warm oak wooden desk top with visible natural grain and a few faint scratches`
- `black wool felt fabric with soft visible fibres and a little lint`
- `a sheet of brown kraft paper, slightly creased, lying on a wooden desk whose edge shows only at the far corners`
- `a large pad of pale blue-lined graph paper filling the frame, slightly curled at one corner`
- `a natural cork board surface with fine speckled texture`
- `a dark charcoal linoleum craft desk top with faint dust and paper offcut crumbs`
- `a sheet of thick cream cold-press watercolour paper with visible tooth, taped at the corners with masking tape onto a grey desk`

The skill uses six desks; give it any number and it repeats them in order.

## Cutouts (sheets of objects on white)

Every sheet uses the same frame. Replace `OBJECTS` with one of the lists below.

```
A real studio photograph shot straight down from directly overhead (flat lay), square, on a pure seamless white background with soft even light and only a faint contact shadow. OBJECTS Laid out in a tidy grid with wide white gaps between them, none touching, none cropped by the frame unless stated. No text, no logos, no brand names. Sharp, realistic, opaque solid objects, not an illustration.
```

Craft tools:

```
Six craft tools laid out in a tidy 3 by 2 grid with wide white gaps between them, none touching, none cropped: a pair of scissors with red handles (closed), a roll of beige masking tape, a yellow pencil, a silver craft knife with a cap, a white glue stick with a red cap, a small steel ruler. No text, no hands, no logos.
```

Money, laptop, phone, clapperboard:

```
Four objects in a 2 by 2 grid: a thick stack of green paper banknotes held by a paper band (generic play money, no readable denomination), a closed silver laptop, a black smartphone with a blank dark screen, a film clapperboard with blank white slate.
```

Desk clutter:

```
Six objects in a 3 by 2 grid: a crumpled ball of white paper, a pad of yellow sticky notes, two black binder clips, a white ceramic mug of black coffee, a pink rubber eraser, a small pile of torn coloured paper scraps.
```

Hands (for a hand that places or presses a cutout):

```
Two things side by side with a wide gap: on the left a man's bare right hand and forearm entering from the bottom edge of the frame, palm down, fingers together pressing flat as if sticking something down; on the right a man's bare right hand and forearm entering from the bottom edge, thumb and index finger pinching as if holding the corner of a card. Both forearms are cropped by the bottom edge. Light skin, short sleeves not visible.
```

Change the hands to match your own skin tone and sleeves.

## Tips from the real run

- Mostly white objects (a white glue stick, a blank slate) can lose part of their body with the
  white background. Ask for a light grey background instead, or pick objects with colour.
- Keep "wide white gaps, none touching": touching objects come out as one cutout.
- Any other picture works too. A screenshot or a photo with a busy background is kept whole, like a
  printed photo cut out with scissors.

## Running the same prompts through the Codex CLI

The example run sent each prompt to Codex with this line in front, then copied the image Codex saved:

```
Use your built-in image generation tool to generate ONE image. Do not write code, do not copy or move any file, do not run shell commands. Generate the image, then reply with the single word DONE.

Image: <the prompt>
```
