# Google Flow prompts v2: real-time UGC style

**Why v1 failed:**
1. Flow does not copy motion from an uploaded video. It only uses text, start/end frames or image ingredients, so the reference clips never reached the model.
2. v1 used words like "slowly", "calm", "soft", "cinematic" and "shallow depth of field", which push Veo into slow motion.

**How v2 fixes it:** every prompt describes the reference clip's movement second by second, at normal speed, in the reference's actual style. That style is a phone fixed on a tripod at chest height, a girl talking straight to the lens, and quick snappy gestures.

## Characters (paste exactly, every time)
- **YUNA:** a 21-year-old Japanese woman with a youthful, fresh face, small face shape, big bright eyes, see-through blunt bangs and shoulder-length glossy black hair, soft natural Tokyo-style makeup with rosy blush and glossy pink lips, dewy skin, slim petite build, playful energetic expression.
- **MEI:** a 22-year-old Japanese woman with a youthful, fresh face, soft round eyes, wispy see-through bangs and long straight dark-brown hair, light natural makeup with peach blush and glossy lips, clear dewy skin, slim build, bright cheerful smile.

These lines match the look of the reference clips (age range, bangs, hair, makeup style, trendy Tokyo street fashion) without copying any real person's face.

## Style line (end of every prompt)
> Shot on a smartphone fixed on a tripod at chest height, vertical 9:16, 8 seconds, everything at normal real-time speed with quick, energetic, natural movements, like a casual TikTok/YouTube Shorts video. Sharp focus, everyday indoor lighting, no camera movement unless stated. She talks directly to the camera with lively facial expressions and lip movement matching the voiceover. Both are young adult women aged 21–22 with youthful faces, styled like trendy young Tokyo influencers, and are original characters. Avoid older-looking faces: no wrinkles, no mature styling. No slow motion, no text on screen, no subtitles, no logos.
> Voiceover (upbeat young female voice, English, natural fast conversational pace): "..."

---

### 01 · Intro, two outfits (ref. scenes 01–02)
YUNA and MEI stand side by side against a plain white wall in a bright apartment, filling the frame from the knees up. YUNA wears denim shorts, a white T-shirt and a light grey open cardigan. MEI wears a colorful pleated mini skirt in pink, yellow and sky-blue and a cream short-sleeve top.
0–2 s: both put their hands behind their heads and do a quick playful hip sway.
2–4 s: they bounce on their toes and each throws a fast peace sign at the lens.
4–6 s: YUNA points at the camera while MEI waves both hands.
6–8 s: both lean toward the lens and grin.
**Voiceover:** "Ever wondered how Japanese girls de-stress? Here are three habits you didn't know about!"

### 02 · Habit 1: bookstore (ref. scenes 03–04)
YUNA in a cream ribbed sweater and black shorts stands by a big window inside a bookstore, framed from the thighs up.
0–2 s: one hand on her hip, she snaps the other hand up holding one finger.
2–4 s: she smiles and nods twice.
4–6 s: quick cut-feel turn: she steps to the shelf, tilts her head and looks shyly at the books.
6–8 s: she glances back at the camera with a small smile.
**Voiceover:** "Number one: lots of Japanese girls spend hours in bookstores."

### 03 · Browsing (ref. scenes 05–06)
MEI in a cream oversized knit sweater and a long pleated skirt.
0–2 s: she pops her head out from behind a tall library bookshelf and grins at the camera.
2–5 s: she steps out, grabs a magazine from the shelf and flips two pages quickly.
5–8 s: she looks up at the lens and laughs.
**Voiceover:** "They don't even buy anything. Just browsing magazines is the way they wind down."

### 04 · Book-on-head (ref. scenes 07–08)
YUNA in an oversized graphic tee and a plaid skirt sits on a stool on a black-and-white checkered café floor.
0–3 s: she balances an open book on her head and sways side to side, giggling.
3–5 s: the book slips and she catches it.
5–8 s: wide shot in a bright store aisle: MEI does a quick playful kick and twirl.
**Voiceover:** "It's their little escape from a busy day."

### 05 · Habit 2: café (ref. scenes 09–10)
MEI in a fitted blue-grey knit top and light jeans stands in a white room.
0–2 s: two quick thumbs-ups toward the lens and a little bounce.
2–4 s: she says something excitedly, still giving thumbs-up.
4–8 s: switch to her seated at a cozy café table in a navy cardigan, lifting a white coffee cup with both hands and taking a quick sip.
**Voiceover:** "Number two: a cozy café is their favorite escape."

### 06 · Window coffee (ref. scenes 11–13)
YUNA in a black beanie, round glasses and a black leather jacket sits at a café window with an iced latte.
0–3 s: she lifts the latte, takes a sip and looks out at the street.
3–5 s: she turns back to the lens and smiles.
5–8 s: she taps the cup and raises it toward the camera like a toast.
**Voiceover:** "A warm drink, a quiet corner, and time away from the world."

### 07 · Habit 3: alone (ref. scenes 14–15)
MEI in a white fitted tee with a small shoulder bag, standing in a garden full of green plants.
0–2 s: she leans in close to the lens, eyebrows up.
2–5 s: she steps back, turns her body sideways and looks over her shoulder at the camera.
5–8 s: she flips her hair and smiles confidently.
**Voiceover:** "And lastly, doing things alone is totally normal."

### 08 · Gym and shopping (ref. scenes 16–18)
YUNA in a pink zip-up sports top and black leggings at a cable machine in a modern gym.
0–3 s: she pulls the handle in two quick reps, then grins at the camera.
3–5 s: she wipes her forehead and gives a thumbs-up.
5–8 s: switch to her in a striped long-sleeve top pushing a shopping cart quickly down a warehouse supermarket aisle toward the camera.
**Voiceover:** "Working out alone, shopping alone, eating alone. Nobody thinks it's weird."

### 09 · Self-care (ref. scenes 19–20)
MEI in a grey knit sweater at a Japanese restaurant counter with a set meal.
0–2 s: she holds up a big bucket of fried chicken bites close to the lens and takes a bite.
2–5 s: she chews, does a happy little shoulder dance and points at the food.
5–8 s: she puts a hand to her chest, looks at the camera and nods.
**Voiceover:** "For them, it's not loneliness. It's self-care."

---

## Tips for Flow / Veo
- **Lock the age with a start image first (most reliable).** Ages are much easier to control in a still image than in video. Generate YUNA and MEI as images (front-facing, waist up, plain background), regenerate until they look 21–22, then use those images as ingredients / start frames for every clip.
- **Use "Frames to Video" for the closest match.** First make a start image of YUNA or MEI in the right pose and place, either with Flow's image tool or with the character lines above. Then animate it with the prompt. The start frame fixes composition and outfit; the beats fix the motion. Don't use frames of the real women from the reference as start images.
- **Choose the "Quality" model for faces and hands, and generate 2–4 versions per prompt.** Veo varies a lot between seeds.
- **If it still looks slow:** remove any adjectives about mood, keep the beats, and add "fast-paced, energetic, real-time" at the start of the prompt.
- **If the voices differ between clips:** generate without voiceover and I'll make one consistent narration and captions in FilmCraft.
- **Save the results as `v01.mp4` … `v09.mp4`** in this folder.
