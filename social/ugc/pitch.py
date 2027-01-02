"""Adds the 2-second Archi Studio card to the end of a finished 1080x1920, 30 fps Reel. The Reel itself is not changed.

    python3 social/ugc/pitch.py <reel.mp4> <new file.mp4>

The card is reel-studio/src/Pitch.tsx. Its sound (one soft chord, two quiet taps) is made here, so there is no licence to clear.
"""
import math, pathlib, struct, subprocess, sys, tempfile, wave

SR, SECONDS = 48000, 2
STUDIO = pathlib.Path(__file__).parent / "reel-studio"


def tone(path):
    n = SR * SECONDS
    out = [0.0] * n
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def add(midi, at, gain, decay, overtone):
        f, i0 = hz(midi), int(at * SR)
        for i in range(i0, n):
            t = (i - i0) / SR
            out[i] += gain * min(1, t / 0.006) * math.exp(-t / decay) * (math.sin(2 * math.pi * f * t) + overtone * math.sin(2 * math.pi * 3.93 * f * t) * math.exp(-t / 0.035))
    for m in (45, 57, 60, 64, 67):  # A minor 7, the chord the museum Reel ends on
        add(m, 0.0, 0.055, 0.55, 0.0)
    add(76, 0.0, 0.07, 0.17, 0.4)
    add(81, 0.23, 0.07, 0.17, 0.4)  # with the web address
    fade = int(0.4 * SR)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<hh", *[int(32767 * max(-1, min(1, v * min(1, (n - i) / fade))))] * 2) for i, v in enumerate(out)))


def main(src, dst):
    src, dst = pathlib.Path(src).resolve(), pathlib.Path(dst).resolve()
    if src == dst or dst.exists():
        sys.exit(f"{dst} already exists; choose a new name")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        subprocess.run(["npx", "remotion", "render", "src/index.ts", "Pitch", str(tmp / "card"), "--sequence", "--image-format=png", "--log=error"], cwd=STUDIO, check=True)
        first = sorted((tmp / "card").glob("*.png"))[0].name
        digits = len(first.split("-")[-1].split(".")[0])
        tone(tmp / "tone.wav")
        rng = "scale=out_color_matrix=bt709:out_range=pc,format=yuvj420p,setsar=1,fps=30"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-framerate", "30", "-i", tmp / "card" / f"element-%0{digits}d.png", "-i", tmp / "tone.wav",
                        "-filter_complex", f"[0:v]{rng}[a];[1:v]{rng}[b];[0:a]aresample={SR},aformat=channel_layouts=stereo[x];[2:a]aformat=channel_layouts=stereo[y];[a][x][b][y]concat=n=2:v=1:a=1[v][s]",
                        "-map", "[v]", "-map", "[s]", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-color_range", "pc", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", dst], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
