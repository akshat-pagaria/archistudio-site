# Make one ad (about 20 minutes)

**Before the first ad only:** do the one-time setup in `README.md` (Lena's reference photo + the Skill).

1. **Pick the ad.** Take the next one from `ads.md` (start with 1, 3, 4), or in Gemini ask
   "Write me one Archi Studio ad: jury tomorrow, selfie, studio at night" (the Skill picks it up). If a line runs
   past 22 words, ask it to shorten that line.
2. **Clip 1.** gemini.google.com on your **personal** account → new chat → **+ → Create video** → Portrait,
   Format: Video → attach `social/ugc/refs/lena-front.jpg` (skits: `lena-theo.jpg`) → paste the Clip 1 prompt →
   generate.
3. **Check it** (10 seconds): same Lena (bob, fringe, round glasses, black sweater)? Lips match? No subtitles or
   stray text? No readable laptop screen or invented drawings in close-up? Five fingers? Sounds like a person, not
   an announcer? If not, re-roll or see "When a take goes wrong" in `veo-prompt-template.md`.
4. **Clip 2.** New chat, same steps with the Clip 2 prompt. Listen for the site name: it should sound like
   "Archie Studio A-I dot com".
5. **Download both** into `~/Downloads`.
6. **Join them.** Copy the "Join with" line from the ad, for example:

   ```bash
   social/ugc/make_ad.sh ~/Downloads/clip1.mp4 ~/Downloads/clip2.mp4 --tight --board 2 -o ~/Desktop/ad-01.mp4
   ```

   `--tight` cuts the second of silence Gemini puts at the start of each clip. `--board 2` floats the real sample
   (loose sheets, then the A1 board) over the top of clip 2 for 4 seconds while Lena keeps talking; `--sketch 2`
   and `--screen 2` are the other cards. The end card goes on by itself. Or just ask Claude: "join these two
   clips into ad 1".
7. **Watch the whole ad once** before posting: the card shouldn't cover anything that matters (if Lena points at
   the wrong moment, that's fine; the card is what people read).
8. **Post in Instagram** as a Reel:
   - Captions: the auto-captions option in the Reels editor, or the free Edits app. Big, centred, away from the
     bottom and right edge, where Instagram's buttons sit.
   - On-screen text from the ad for the first 2 seconds.
   - Music off, or a trending sound at very low volume under the voice.
   - Paste the caption and hashtags from the ad.
   - **Turn on the AI label** ("AI info" / "Add AI label", under advanced settings). Always.
9. **Log it:** ad number, hook, date, and after 48 h the views, 3-second hold rate and link taps. Keep the hooks that
   hold people; reuse their clip 2 with a new hook from the "10 more hooks" list.

Rough cost: 2–4 video generations per ad. The Plus plan allowed 8 Gemini videos a day for ReadOnKindle, so about
2–3 ads a day at most, more through Flow credits. No extra money.
