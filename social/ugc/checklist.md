# Make one Reel (about 15–20 minutes)

**Before the first Reel only:** do the one-time setup in `README.md` (Lena's reference photo + the Skill).

1. **Pick the Reel.** Take the next one from `ads.md` (start with 2, 4 and 5), or in Gemini ask "Write me one
   Archi Studio reel: model photos at 2am" (the Skill picks it up). Aim for about 2 selling Reels to 1 jab.
2. **Make the clip(s).** gemini.google.com on your **personal** account → new chat → **+ → Create video** →
   Portrait, Format: Video → attach `social/ugc/refs/lena-front.jpg` (skit: `lena-theo.jpg`) → paste the clip
   prompt → generate. Stories and the skit have two clips: one new chat each.
3. **Check each clip** (10 seconds): same Lena (bob, fringe, round glasses, black sweater)? No subtitles or stray
   text? No readable laptop screen or invented drawings in close-up? Five fingers?
   - Talking clips: lips match? Sounds like a person? The site should sound like "Archie Studio A-I dot com".
   - Silent clips: really silent (no talking, no music)? Does the action read without words?
   If not, re-roll or see "When a take goes wrong" in `veo-prompt-template.md`.
4. **Download** into `~/Downloads`.
5. **Join.** Copy the "Join with" line from the Reel, swapping in your file names, for example:

   ```bash
   social/ugc/make_ad.sh ~/Downloads/clip1.mp4 card:board -o ~/Desktop/reel-02.mp4
   ```

   - `card:board` adds the real sample (loose sheets, then the A1 board) full screen for 4.5 s after the clip.
   - `--split 1:sketch` turns clip 1 into a split screen: the real card on top, Lena below.
   - `--tight` (talking clips only) cuts the second of silence Gemini puts at the start.
   - `--no-end` (jabs) leaves off the end card.
   Or just ask Claude: "join these two clips into reel 1".
6. **Watch it once** on your phone before posting. In a split screen, Lena's face should sit in the bottom half;
   if it's cut off, re-roll the clip (the prompt asks for space above her head).
7. **Post in Instagram** as a Reel:
   - **On-screen text** from the Reel: Instagram's text tool, big, lower case, centred in the upper third. For a
     studio moment, the hook over the clip and the payoff over the card.
   - **Sound:** talking clips keep the voice (music off or very low). Studio moments: pick a trending sound.
   - **Captions** on talking clips: Instagram's auto-captions or the free Edits app, away from the bottom and right
     edges where Instagram's buttons sit.
   - Paste the caption and hashtags from the Reel ("Link in bio" version unless you've decided to answer DMs).
   - **Turn on the AI label** ("AI info" / "Add AI label", under advanced settings). Always.
8. **Log it:** Reel number, format, hook, date, and after 48 h the views, **shares**, saves and link taps. Shares
   matter most (they push a Reel past its first 150 viewers). Keep the hooks that get shared; reuse their card with a
   new hook from the "10 more hooks" list.

Rough cost: a studio moment or split screen is 1 video generation; a story or skit is 2. The Plus plan allowed 8
Gemini videos a day for ReadOnKindle, so 3–5 Reels a day at most, more through Flow credits. No extra money.
