# Video prompt template (Gemini Create video / Veo / Flow)

Every clip prompt has the same parts, in this order. The Skill (`skill/archistudio-ugc/SKILL.md`) and `ads.md`
already fill them in; this page is for when you write or fix one by hand.

**Talking clip** (selfie stories, split screens, skits):

```text
[1 CAST]      Lena block + Lena's voice. For skits, also the Theo block + Theo's voice. Word for word.
[2 PROPS]     Laptop block if a laptop shows; drawings block if loose sheets or a model show. Word for word.
[3 SCENE]     Scene: <one place>. <one action, start to end, in 1–2 sentences>.
[4 DIALOGUE]  Dialogue, in this order, lips in sync: Lena says to the camera: "<15–22 words>"
              (skit: Theo says: "<short>" Then Lena says: "<line>")
[5 STYLE]     Selfie style block (or skit style block). Split-screen clips add the framing block.
[6 AUDIO]     Audio block (only the spoken lines, no music, no subtitles, no text, no logos). Word for word.
```

**Silent studio moment** (the most-viewed format among architecture students, see `research.md`):

```text
[1 CAST]      Lena block only (no voice block). Word for word.
[2 PROPS]     Laptop / drawings blocks if they show.
[3 SCENE]     Scene: <one place>. <one small, real action: gluing a model, pinning a sheet, walking in>.
[4]           Nobody speaks in this clip.
[5 STYLE]     Studio-moment style block (candid, she doesn't look at the camera). Word for word.
[6 AUDIO]     Silent audio block (room sound only, nobody speaks, no music, no text). Word for word.
```

The hook for a studio moment is the **on-screen text** you add in Instagram, not something in the video. The
word-for-word blocks live in `build_kit.py` (and are printed in full in the Skill and in every Reel).

## Rules that matter most

| Rule | Why |
|---|---|
| **15–22 spoken words per talking clip** | About 8 seconds of natural speech. More, and the line gets rushed or cut off mid-word |
| **Silent clips: one small action you can say in two sentences** | It has to read without words; the on-screen text carries the joke |
| **One place, one action, one take** | Cuts inside an 8-second clip look like AI. Do cuts between clips instead |
| **Dialogue in double quotes, after "says:"** | Gemini Omni and Veo read quoted text as speech and sync the lips to it |
| **Numbers as words** ("ten p.m.", "A one board", "six forty-nine") | Digits get read out strangely; "A1" can come out as "a-one" or "al" |
| **"Archi Studio A I dot com"**, never "archistudioai.com", in speech | So the voice says the site right |
| **"No subtitles, no captions, no on-screen text"** | Otherwise the model often burns in garbled subtitles you can't remove |
| **Never ask for a readable board, drawing or laptop screen** | AI can't draw real architecture drawings or a real UI; it invents them. Screens face away, drawings stay at an angle. The real proof is the floating card (`make_ad.sh --board / --sketch / --screen`) |
| **"She points up toward the top of the frame"** in a split-screen clip | The real card sits in the top half; the gesture ties her to it |
| **Head and shoulders in the upper half of the frame** (split-screen clips) | `make_ad.sh` keeps a band across the upper-middle of the clip for the bottom half of the split |
| **Attach `lena-front.jpg` every time** | With the same description, it's what keeps her face the same |
| **Vertical 9:16** | Pick Portrait in the tool too, not only in the prompt |

## Three ways to run a prompt

### A. Gemini app, reference photo (default, fastest)

1. gemini.google.com (personal account) → new chat → **+ → Create video**.
2. Portrait, Format: Video.
3. **Add image:** `refs/lena-front.jpg` (skits: `refs/lena-theo.jpg`).
4. Paste the clip prompt. Generate. Make 2 takes of a clip only if the first fails the check.

### B. Gemini app, start frame (when the face drifts or a screen shows)

1. First make the opening frame as an image (Nano Banana): attach `lena-front.jpg` and ask for "this exact woman,
   same glasses, hair and black sweater, in <scene>, <first moment of the action>, vertical 9:16 phone selfie look,
   no readable text". Or use `refs/lena-desk.jpg` / `refs/lena-theo.jpg`.
2. New chat → **Create video** → attach **only that frame** → paste the clip prompt. The video starts from that exact
   picture, so the face, glasses and room are locked from frame one.

### C. Google Flow (flow.google.com), most control, separate credits

Flow runs on credits, separate from the Gemini app's daily limit. ReadOnKindle's clips cost 30 credits each
(Omni 1.2 Flash, 9:16, 720p, 10 s, 1 output), from 50 free daily credits plus 200 monthly on Plus. Check the number
Flow shows before you approve.

1. New project → **Add media → Upload** `lena-front.jpg` (and `lena-theo.jpg`). Flow asks once that you have the
   rights to the images.
2. In the agent box on the right, ask for exactly one video: name the model, 9:16, 720p, 10 s, the ingredient
   image by file name, and paste the prompt "word for word, do not rewrite it".
3. The agent shows the cost and waits. Pick **Approve**, not "Always approve in project".
4. Download → 720p. Join with `make_ad.sh` as usual.

## When a take goes wrong

| Problem | Fix |
|---|---|
| Her face is a different person, or the glasses vanish | Use method B (start frame). Make sure the cast block is unchanged |
| Words cut off at the end | Cut the line to 18 words or fewer |
| The voice says "arch-eye" or "Archee-oh" | Write "Arkee Studio A I dot com" in that clip's line (speech only; the end card still shows the real name) |
| "A1" sounds wrong | Keep it written as "A one" |
| Garbled subtitles or text appear | Keep the audio block's last line. If it persists, crop or cover it with your own captions |
| A readable laptop screen or fake drawings in close-up | Re-roll. Add "the laptop is closed" to the scene, or use method B with `lena-desk.jpg` |
| Wrong mouth talks (skits) | Give the non-speaker an action ("Theo listens, holding his model"). Keep Theo's line very short. Or make it a selfie ad |
| Voice changes between clips | Keep the voice block word for word. Make clip 2 from a still of clip 1 as the start frame |
| Looks too polished / "AI" | Keep the style block. Add "slightly underexposed" or "a little motion blur when she moves". Avoid golden-hour, cinematic or 4K words |
| Background music added | Keep "No music". Turn music down to zero in Instagram if it slips in |
| A silent clip has talking or mumbling | Keep "Nobody speaks in this clip." and the silent audio block. Or mute the clip and use a trending sound |
| Split screen cuts off her face | Re-roll with the framing block, or make her sit further from the phone ("the phone is propped on the desk a little way off") |
| "I encountered an error" | Start a fresh chat and describe the scene without "the previous video" |
