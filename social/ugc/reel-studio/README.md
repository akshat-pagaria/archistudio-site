# reel-studio

Motion-graphics project (Remotion) for Archi Studio's founder Reels: the owner's own voice, their footage blurred as the
backdrop, and animated cards that explain each point.

```bash
python3 ../founder.py            # cut the voice, take pauses out, write public/<reel>/ and src/data/<reel>.json
npx remotion studio              # preview and scrub
npx remotion render FounderBoard out/founder-board.mp4 --crf=19
```

Compositions: `FounderBoard`, `FounderBoardShort`, `FounderPortfolio`. Shared parts are in `src/kit.tsx`
(backdrop, captions, cards, drop box, end card); each Reel's scenes are in `src/Board.tsx` and `src/Portfolio.tsx`.
Everything is timed from the words in `src/data/*.json`, so a new voice cut moves the pictures with it.
Remotion is free for individuals and companies of up to three people.
