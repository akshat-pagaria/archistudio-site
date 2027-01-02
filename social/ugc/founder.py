#!/usr/bin/env python3
"""Founder Reels, step 1: cut the owner's own phone clips to the lines we keep.

The owner films the laptop and talks. This script cuts the voice (word-accurate, from a transcript with word
times), levels it, and writes what the Remotion project in reel-studio/ needs for each Reel:

    reel-studio/public/<reel>/voice.m4a   the cut voice
    reel-studio/src/data/<reel>.json      when each word is said, for captions and for timing the cards

The picture comes from step 2, founder_shot.py.

    python3 social/ugc/founder.py              # every Reel
    cd social/ugc/reel-studio && npx remotion render FounderBoard out/founder-board.mp4

Raw clips: ~/Downloads/IMG_5386.MOV and IMG_5387.MOV. Transcripts: social/ugc/founder/*.json
(mlx_whisper --word-timestamps True --output-format json).
"""
import json, subprocess, sys, tempfile, wave

import numpy as np
from pathlib import Path

HERE = Path(__file__).parent
RAW = Path.home() / "Downloads"
DATA = HERE / "founder"
STUDIO = HERE / "reel-studio"
FPS = 30
SR = 48000

# segs: (first word, last word) of the transcript, in playing order.  fix: caption spelling.  emph: lime words.
# drop: (word, from, to): seconds after that word starts to cut out (an "uh" between two words).
REELS = {
    "board": dict(clip="IMG_5386.MOV", tr="a5386.json",
                  segs=[(96, 106), (7, 17), (113, 130), (70, 77), (133, 148)],
                  fix={127: "jury-ready", 128: "", 14: "architecture", 96: "There's", 7: "This", 113: "You", 70: "Then"}, emph={100, 101, 127, 77, 138, 146}),
    "board-short": dict(clip="IMG_5386.MOV", tr="a5386.json",
                        segs=[(96, 106), (113, 130)],
                        fix={127: "jury-ready", 128: "", 96: "There's", 113: "You"}, emph={100, 101, 127}),
    "portfolio": dict(clip="IMG_5387.MOV", tr="a5387.json",
                      segs=[(32, 47), (48, 64), (65, 65), (66, 69), (12, 18), (84, 97), (98, 101), (106, 107)],
                      fix={12: "We've", 98: "and", 48: "And"}, emph={36, 44, 56, 67, 69, 17, 18, 97, 101}, drop=[(64, 0.25, 1.45)]),
}


def run(cmd):
    subprocess.run(cmd, check=True)


def prep(key: str) -> None:
    r = REELS[key]
    tmp = Path(tempfile.mkdtemp())
    words = [w for s in json.loads((DATA / r["tr"]).read_text())["segments"] for w in s["words"]]
    clip = RAW / r["clip"]
    out = STUDIO / "public" / key
    out.mkdir(parents=True, exist_ok=True)

    segs, t = [], 0.0
    for a, b in r["segs"]:
        s = max(0.0, words[a]["start"] - 0.06)
        if a > 0: s = max(s, words[a - 1]["end"] - 0.02)
        e = words[b]["end"] + 0.12
        if b + 1 < len(words): e = min(e, max(words[b]["end"] + 0.03, words[b + 1]["start"] - 0.02))
        n = round((e - s) * FPS)
        segs.append(dict(a=a, b=b, s=s, n=n, at=t)); t += n / FPS

    # the voice, cut and levelled, as one array
    auds = []
    for i, x in enumerate(segs):
        d = x["n"] / FPS
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{x['s']:.3f}", "-t", f"{d:.4f}", "-i", str(clip), "-vn", "-ac", "1",
             "-ar", str(SR), "-af", f"afade=t=in:d=0.02,afade=t=out:st={d - 0.03:.4f}:d=0.03", str(tmp / f"a{i}.wav")])
        auds.append(tmp / f"a{i}.wav")
    (tmp / "a.txt").write_text("".join(f"file '{p}'\n" for p in auds))
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "a.txt"),
         "-af", "highpass=f=90,afftdn=nf=-25,loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(tmp / "v1.wav")])
    with wave.open(str(tmp / "v1.wav")) as w:
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)

    # pauses out: any stretch quieter than the voice for 0.32 s or more keeps only 0.14 s; plus the hand-marked "uh"s
    def at_of(i):  # where word i starts on the cut timeline
        x = next(x for x in segs if x["a"] <= i <= x["b"])
        return x["at"] + max(0.0, words[i]["start"] - x["s"])
    cuts = [(at_of(i) + a, at_of(i) + b) for i, a, b in r.get("drop", [])]
    hop = SR // 50
    level = np.sqrt(np.array([np.mean(pcm[k:k + hop] ** 2) for k in range(0, len(pcm) - hop, hop)]) + 1e-9)
    quiet = level < 0.18 * np.percentile(level, 80)
    k = 0
    while k < len(quiet):
        if quiet[k]:
            j = k
            while j < len(quiet) and quiet[j]: j += 1
            if (j - k) / 50 >= 0.32 and k > 0 and j < len(quiet): cuts.append((k / 50 + 0.07, j / 50 - 0.07))
            k = j
        else:
            k += 1
    cuts.sort(); merged = []
    for a, b in cuts:
        if merged and a <= merged[-1][1]: merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else: merged.append((a, b))
    def shift(t):  # a time on the cut timeline -> the same moment once the pauses are out
        return t - sum(min(b, t) - a for a, b in merged if a < t)
    keep, pos, ramp = [], 0, SR // 200
    for a, b in merged + [(len(pcm) / SR, len(pcm) / SR)]:
        part = pcm[pos:int(a * SR)].copy()
        if len(part) > 2 * ramp:
            part[:ramp] *= np.linspace(0, 1, ramp); part[-ramp:] *= np.linspace(1, 0, ramp)
        keep.append(part); pos = int(b * SR)
    pcm = np.concatenate(keep)
    with wave.open(str(tmp / "v2.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.astype(np.int16).tobytes())
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(tmp / "v2.wav"), "-c:a", "aac", "-b:a", "192k", str(out / "voice.m4a")])
    total = round(len(pcm) / SR * FPS)

    tl = []
    for x in segs:
        for i in range(x["a"], x["b"] + 1):
            txt = r["fix"].get(i, words[i]["word"].strip())
            t = shift(x["at"] + max(0.0, words[i]["start"] - x["s"]))
            e = shift(x["at"] + min(x["n"] / FPS, words[i]["end"] - x["s"]))
            tl.append(dict(i=i, t=round(t, 3), e=round(max(e, t + 0.05), 3), w=txt, emph=i in r["emph"]))
    (STUDIO / "src" / "data").mkdir(parents=True, exist_ok=True)
    (STUDIO / "src" / "data" / f"{key}.json").write_text(json.dumps(
        dict(fps=FPS, frames=total, segs=[dict(a=x["a"], b=x["b"], at=round(shift(x["at"]), 3), n=x["n"]) for x in segs], words=tl), indent=1))

    print(f"{key}: {total / FPS:.1f}s of voice ({sum(b - a for a, b in merged):.1f}s of pauses out), {len(tl)} words -> {out}")


def sfx() -> None:
    """Three small sounds, made here so there is no licence to worry about. Kept very quiet in the Reels."""
    out = STUDIO / "public" / "sfx"
    out.mkdir(parents=True, exist_ok=True)
    def save(name, x):
        x = (x / max(1e-9, np.abs(x).max()) * 0.7 * 32767).astype(np.int16)
        with wave.open(str(out / name), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
    t = np.arange(int(SR * 0.16)) / SR  # pop: a soft blip that rises a little
    save("pop.wav", np.sin(2 * np.pi * (420 * t + 900 * t * t)) * np.exp(-t * 34) * np.minimum(1, t * 400))
    t = np.arange(int(SR * 0.07)) / SR  # tick: a short wooden tap
    save("tick.wav", (np.sin(2 * np.pi * 1250 * t) + 0.5 * np.sin(2 * np.pi * 2500 * t)) * np.exp(-t * 90) * np.minimum(1, t * 900))
    t = np.arange(int(SR * 0.9)) / SR  # chime: two soft bell notes, a fifth apart
    bell = lambda f, d: np.where(t >= d, np.sin(2 * np.pi * f * (t - d)) * np.exp(-(t - d) * 6) * np.minimum(1, (t - d) * 300), 0)
    save("chime.wav", bell(784, 0) + 0.5 * bell(1568, 0) + 0.9 * bell(1175, 0.09) + 0.4 * bell(2350, 0.09))


if __name__ == "__main__":
    sfx()
    for k in (sys.argv[1:] or list(REELS)):
        prep(k)
