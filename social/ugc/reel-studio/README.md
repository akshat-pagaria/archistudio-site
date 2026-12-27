# reel-studio

Motion-graphics project (Remotion) for Archi Studio's founder Reels: the owner's own voice, their laptop screen sharp
and clear in the middle, a headline above it and animated cards on the keyboard below.

```bash
python3 ../founder.py            # 1. cut the voice, take pauses out, write the word times
uv run --with opencv-python-headless --with numpy python ../founder_shot.py   # 2. steady the footage, hide private bits
npx remotion studio              # preview and scrub
npx remotion render FounderBoard out/founder-board.mp4 --crf=19
```

Compositions: `FounderBoard`, `FounderBoardShort`, `FounderPortfolio`. Shared parts are in `src/kit.tsx`
(footage, safe zones `TOP` and `SHELF`, captions, cards, drop box, end card); each Reel's scenes are in `src/Board.tsx` and `src/Portfolio.tsx`.
Everything is timed from the words in `src/data/*.json`, so a new voice cut moves the pictures with it.
Remotion is free for individuals and companies of up to three people.
