import React from 'react';
import {AbsoluteFill, Easing, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {Audio, Video} from '@remotion/media';
import {BODY, C, DISPLAY, FPS, MONO} from './theme';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const EXIT = Easing.bezier(0.32, 0, 0.67, 0);
export const SHIFT = Easing.bezier(0.33, 0, 0.67, 1);

/** A springy 0 -> 1 that starts at `at`. */
export const pop = (frame: number, at: number, cfg: {damping?: number; stiffness?: number; mass?: number} = {}) =>
  spring({frame: frame - at, fps: FPS, config: {damping: 12, stiffness: 150, mass: 0.7, ...cfg}});

export type Word = {i: number; t: number; e: number; w: string; emph: boolean};
export type ReelData = {fps: number; frames: number; segs: {a: number; b: number; at: number; n: number}[]; words: Word[]};

export const timing = (d: ReelData) => {
  const byI = new Map(d.words.map((w) => [w.i, w]));
  return {
    /** frame on which word `i` of the transcript is said */
    f: (i: number) => Math.round(byI.get(i)!.t * FPS),
    seg: (k: number) => Math.round(d.segs[k].at * FPS),
    end: d.frames,
  };
};

/** Springs in at `at`, drifts a little while it holds, leaves at `out`. */
export const Pop: React.FC<{
  at: number; out?: number; x?: number; y?: number; w?: number; h?: number; rot?: number; dy?: number; float?: number;
  seed?: number; z?: number; exit?: 'up' | 'down' | 'shrink'; style?: React.CSSProperties; children: React.ReactNode;
}> = ({at, out, x = 0, y = 0, w, h, rot = 0, dy = 90, float = 5, seed = 0, z, exit = 'up', style, children}) => {
  const frame = useCurrentFrame();
  if (frame < at || (out !== undefined && frame > out + 9)) return null;
  const a = at === 0 ? 1 : pop(frame, at);
  const b = out === undefined ? 0 : interpolate(frame, [out, out + 9], [0, 1], {...clamp, easing: EXIT});
  const bob = Math.sin((frame + seed * 37) / 24) * float;
  const sway = float ? Math.sin((frame + seed * 53) / 31) * 0.35 : 0;
  const leave = exit === 'up' ? -90 * b : exit === 'down' ? 120 * b : 0;
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y, width: w, height: h, zIndex: z,
        opacity: (at === 0 ? 1 : Math.min(1, (frame - at + 1) / 3)) * (1 - b),
        translate: `0px ${(1 - a) * dy + bob + leave}px`,
        rotate: `${rot + (1 - a) * (rot >= 0 ? 5 : -5) + sway}deg`,
        scale: String((0.8 + 0.2 * a) * (1 - (exit === 'shrink' ? 0.5 : 0.08) * b)),
        ...style,
      }}
    >
      {children}
    </div>
  );
};

export const Card: React.FC<{bg?: string; pad?: number | string; radius?: number; shadow?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({
  bg = C.cream, pad = 44, radius = 36, shadow = 12, style, children,
}) => (
  <div
    style={{
      background: bg, border: `5px solid ${C.ink}`, borderRadius: radius, boxShadow: `${shadow}px ${shadow}px 0 ${C.ink}`,
      padding: pad, boxSizing: 'border-box', width: '100%', height: '100%', ...style,
    }}
  >
    {children}
  </div>
);

export const Label: React.FC<{color?: string; size?: number; style?: React.CSSProperties; children: React.ReactNode}> = ({color = C.ink, size = 26, style, children}) => (
  <div style={{fontFamily: MONO, fontWeight: 700, fontSize: size, letterSpacing: '0.09em', textTransform: 'uppercase', color, whiteSpace: 'nowrap', ...style}}>{children}</div>
);

export const Pill: React.FC<{bg?: string; size?: number; mono?: boolean; style?: React.CSSProperties; children: React.ReactNode}> = ({bg = C.lime, size = 34, mono, style, children}) => (
  <div
    style={{
      display: 'inline-flex', alignItems: 'center', gap: 14, background: bg, border: `4px solid ${C.ink}`, borderRadius: 999,
      boxShadow: `6px 6px 0 ${C.ink}`, padding: `${Math.round(size * 0.36)}px ${Math.round(size * 0.8)}px`, whiteSpace: 'nowrap',
      fontFamily: mono ? MONO : BODY, fontWeight: 700, fontSize: size, letterSpacing: mono ? '0.08em' : '-0.01em',
      textTransform: mono ? 'uppercase' : 'none', color: C.ink, lineHeight: 1.1, ...style,
    }}
  >
    {children}
  </div>
);

export const Spark: React.FC<{size: number; color?: string; style?: React.CSSProperties}> = ({size, color = C.ink, style}) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={style}>
    <path d="M50 0 C54 34 66 46 100 50 C66 54 54 66 50 100 C46 66 34 54 0 50 C34 46 46 34 50 0Z" fill={color} stroke={C.ink} strokeWidth={color === C.ink ? 0 : 5} strokeLinejoin="round" />
  </svg>
);

/** The owner's own footage, blurred and warmed: it moves behind everything, and hides the browser bar. */
export const Backdrop: React.FC<{src: string}> = ({src}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: C.ink, overflow: 'hidden'}}>
      <AbsoluteFill style={{scale: String(1.14 + frame * 0.00012), filter: 'blur(9px) brightness(1.32) saturate(1.3)'}}>
        <Video src={staticFile(src)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(155deg, rgba(255,216,77,0.26) 0%, rgba(255,90,54,0.24) 100%)'}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(27,26,23,0.5) 0%, rgba(27,26,23,0.08) 24%, rgba(27,26,23,0.08) 60%, rgba(27,26,23,0.62) 100%)'}} />
    </AbsoluteFill>
  );
};

export const BrandChip: React.FC<{out: number}> = ({out}) => (
  <Pop at={0} out={out} x={70} y={208} dy={-40} float={0} exit="up">
    <div style={{display: 'inline-flex', alignItems: 'center', gap: 14, background: C.cream, border: `4px solid ${C.ink}`, borderRadius: 22, boxShadow: `6px 6px 0 ${C.ink}`, padding: '10px 22px 10px 10px'}}>
      <Img src={staticFile('img/logo.png')} style={{width: 52, height: 52, borderRadius: 13, border: `3px solid ${C.ink}`}} />
      <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 34, letterSpacing: '-0.02em', color: C.ink}}>Archi Studio</div>
    </div>
  </Pop>
);

type Bit = string | {hi: string};
/** Big headline straight on the backdrop. `{hi}` words get a lime marker stroke that wipes in at `hiAt`. */
export const Headline: React.FC<{lines: Bit[][]; at: number; out?: number; y: number; size?: number; hiAt?: number; x?: number; ink?: boolean}> = ({
  lines, at, out, y, size = 92, hiAt, x = 70, ink,
}) => {
  const frame = useCurrentFrame();
  if (frame < at || (out !== undefined && frame > out + 8)) return null;
  const b = out === undefined ? 0 : interpolate(frame, [out, out + 8], [0, 1], {...clamp, easing: EXIT});
  const base = ink ? C.ink : C.cream;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: 1080 - 2 * x, opacity: 1 - b, translate: `0px ${-50 * b}px`}}>
      {lines.map((line, li) => {
        const a = at === 0 ? 1 : pop(frame, at + li * 3, {damping: 14});
        const settle = at === 0 ? 1 + 0.05 * (1 - pop(frame, li * 2, {damping: 14})) : 1;
        return (
          <div
            key={li}
            style={{
              fontFamily: DISPLAY, fontWeight: 800, fontSize: size, lineHeight: 1.1, letterSpacing: '-0.035em', color: base, whiteSpace: 'nowrap',
              textShadow: ink ? 'none' : `5px 5px 0 ${C.ink}`, opacity: Math.min(1, a * 3), translate: `0px ${(1 - a) * 60}px`,
              scale: String(settle), transformOrigin: '0% 60%',
            }}
          >
            {line.map((bit, bi) => {
              if (typeof bit === 'string') return <span key={bi}>{bit}</span>;
              const wipe = interpolate(frame, [(hiAt ?? at) + 2, (hiAt ?? at) + 11], [0, 1], {...clamp, easing: SHIFT});
              return (
                <span key={bi} style={{position: 'relative', display: 'inline-block', padding: `0 ${size * 0.14}px`, margin: `0 ${-size * 0.06}px`}}>
                  <span style={{position: 'absolute', inset: `${size * 0.08}px 0 ${size * 0.02}px 0`, background: C.lime, border: `4px solid ${C.ink}`, borderRadius: size * 0.2, rotate: '-1.5deg', scale: `${wipe} 1`, transformOrigin: '0% 50%', opacity: wipe > 0.02 ? 1 : 0}} />
                  <span style={{position: 'relative', color: wipe > 0.55 ? C.ink : base, textShadow: wipe > 0.55 || ink ? 'none' : `5px 5px 0 ${C.ink}`}}>{bit.hi}</span>
                </span>
              );
            })}
          </div>
        );
      })}
    </div>
  );
};

const chunksOf = (d: ReelData) => {
  const segStart = new Set(d.segs.map((s) => s.a));
  const out: Word[][] = [];
  let cur: Word[] = [];
  for (const w of d.words) {
    if (!w.w) continue;
    const prev = cur[cur.length - 1];
    const len = cur.reduce((n, x) => n + x.w.length + 1, 0) + w.w.length;
    if (prev && (cur.length >= 3 || len > 16 || segStart.has(w.i) || /[.?!]$/.test(prev.w) || w.t - prev.e > 0.45)) {
      out.push(cur);
      cur = [];
    }
    cur.push(w);
  }
  if (cur.length) out.push(cur);
  return {out, segStart};
};

/** Word-by-word captions: the owner's own words, the word being said in lime. */
export const Captions: React.FC<{data: ReelData; y?: number}> = ({data, y = 1352}) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const {out: chunks} = React.useMemo(() => chunksOf(data), [data]);
  const k = chunks.findIndex((c, n) => {
    const start = c[0].t - 0.04;
    const next = chunks[n + 1]?.[0].t ?? Infinity;
    const end = Math.min(next - 0.04, c[c.length - 1].e + 0.5);
    return t >= start && t < end;
  });
  if (k < 0) return null;
  const c = chunks[k];
  const a = pop(frame, Math.round(c[0].t * FPS) - 1, {damping: 15, stiffness: 220, mass: 0.5});
  return (
    <div style={{position: 'absolute', left: 40, right: 40, top: y, height: 110, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 36, scale: String(0.9 + 0.1 * a), opacity: Math.min(1, a * 4)}}>
      {c.map((w, n) => {
        const said = t >= w.t - 0.03;
        const now = said && t < (c[n + 1]?.t ?? w.e + 0.5) - 0.03;
        const txt = w.w.replace(/[.,]+$/, '');
        const p = pop(frame, Math.round(w.t * FPS), {damping: 11, stiffness: 260, mass: 0.45});
        return (
          <span
            key={w.i}
            style={{
              fontFamily: DISPLAY, fontWeight: 800, fontSize: 74, letterSpacing: '-0.03em', lineHeight: 1,
              color: now || (said && w.emph) ? C.lime : C.cream, opacity: said ? 1 : 0.55,
              WebkitTextStroke: `11px ${C.ink}`, paintOrder: 'stroke fill', textShadow: `0 7px 0 ${C.ink}`,
              scale: String(now ? 1 + 0.06 * p : 1), translate: `0px ${now ? -6 * p : 0}px`,
            }}
          >
            {txt}
          </span>
        );
      })}
    </div>
  );
};

/** A burst of sparkles from one point. */
export const Burst: React.FC<{at: number; x: number; y: number; n?: number; r?: number}> = ({at, x, y, n = 12, r = 520}) => {
  const frame = useCurrentFrame();
  if (frame < at || frame > at + 34) return null;
  const a = pop(frame, at, {damping: 18, stiffness: 90, mass: 0.8});
  const fade = interpolate(frame, [at + 16, at + 34], [1, 0], clamp);
  const cols = [C.lime, C.sun, C.coral, C.cream];
  return (
    <>
      {Array.from({length: n}).map((_, i) => {
        const ang = (i / n) * Math.PI * 2 + 0.4;
        const rr = r * (0.55 + ((i * 7) % 5) / 9) * a;
        const s = 34 + ((i * 13) % 4) * 16;
        return <Spark key={i} size={s} color={cols[i % 4]} style={{position: 'absolute', left: x + Math.cos(ang) * rr - s / 2, top: y + Math.sin(ang) * rr * 1.25 - s / 2, opacity: fade, rotate: `${frame * 5 + i * 40}deg`, scale: String(0.4 + 0.6 * a)}} />;
      })}
    </>
  );
};

/** Closing card: cream paper rises over everything. */
export const EndCard: React.FC<{at: number; title: [string, string]; url: string; line: string; fine: string; size?: number; art?: React.ReactNode}> = ({at, title, url, line, fine, size = 112, art}) => {
  const frame = useCurrentFrame();
  if (frame < at) return null;
  const up = pop(frame, at, {damping: 19, stiffness: 120, mass: 0.9});
  const it = (n: number) => pop(frame, at + 7 + n * 3, {damping: 13});
  const row = (n: number): React.CSSProperties => ({opacity: Math.min(1, it(n) * 3), translate: `0px ${(1 - it(n)) * 70}px`});
  const wipe = interpolate(frame, [at + 18, at + 28], [0, 1], {...clamp, easing: SHIFT});
  return (
    <AbsoluteFill style={{translate: `0px ${(1 - up) * 1920}px`, background: C.cream, borderTop: `6px solid ${C.ink}`}}>
      {art && <div style={{position: 'absolute', right: 86, top: 236, rotate: `${5 + Math.sin(frame / 20) * 1.2}deg`, scale: String(it(1)), transformOrigin: '60% 60%'}}>{art}</div>}
      <Spark size={art ? 84 : 120} color={C.coral} style={{position: 'absolute', left: art ? 600 : 840, top: art ? 250 : 330, rotate: `${frame * 1.2}deg`, scale: String(it(1))}} />
      <Spark size={70} color={C.sun} style={{position: 'absolute', left: 110, top: 1330, rotate: `${-frame * 1.6}deg`, scale: String(it(4))}} />
      <Spark size={54} color={C.lime} style={{position: 'absolute', left: 900, top: 1210, rotate: `${frame * 2}deg`, scale: String(it(5))}} />
      <div style={{position: 'absolute', left: 80, top: 470, display: 'flex', alignItems: 'center', gap: 22, ...row(0)}}>
        <Img src={staticFile('img/logo.png')} style={{width: 96, height: 96, borderRadius: 24, border: `5px solid ${C.ink}`, boxShadow: `7px 7px 0 ${C.ink}`}} />
        <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 60, letterSpacing: '-0.03em', color: C.ink}}>Archi Studio</div>
      </div>
      <div style={{position: 'absolute', left: 80, top: 650, fontFamily: DISPLAY, fontWeight: 800, fontSize: size, lineHeight: 1.08, letterSpacing: '-0.04em', color: C.ink, whiteSpace: 'nowrap'}}>
        <div style={row(1)}>{title[0]}</div>
        <div style={row(2)}>
          <span style={{position: 'relative', display: 'inline-block', padding: '0 18px', marginLeft: -18}}>
            <span style={{position: 'absolute', inset: '10px 0 4px 0', background: C.lime, border: `5px solid ${C.ink}`, borderRadius: 24, rotate: '-1.2deg', scale: `${wipe} 1`, transformOrigin: '0% 50%', opacity: wipe > 0.02 ? 1 : 0}} />
            <span style={{position: 'relative'}}>{title[1]}</span>
          </span>
        </div>
      </div>
      <div style={{position: 'absolute', left: 80, top: 960, ...row(3)}}>
        <Pill bg={C.ink} size={url.length > 20 ? 38 : 58} style={{color: C.cream, fontFamily: DISPLAY, fontWeight: 800, boxShadow: `8px 8px 0 ${C.coral}`, letterSpacing: '-0.02em'}}>
          {url} <span style={{color: C.lime}}>→</span>
        </Pill>
      </div>
      <div style={{position: 'absolute', left: 80, top: 1118, width: 920, fontFamily: BODY, fontWeight: 700, fontSize: 44, lineHeight: 1.25, color: C.ink, whiteSpace: 'pre-line', ...row(4)}}>{line}</div>
      <div style={{position: 'absolute', left: 80, top: line.includes('\n') ? 1300 : 1250, ...row(5)}}>
        <Label size={24} style={{opacity: 0.75}}>{fine}</Label>
      </div>
    </AbsoluteFill>
  );
};

/** Pops up at `at`, bobs, then at `fly` arcs into the point (tx, ty) and is gone. */
export const Flyer: React.FC<{at: number; fly: number; x: number; y: number; w: number; h: number; r: number; tx: number; ty: number; n: number; children: React.ReactNode}> = ({at, fly, x, y, w, h, r, tx, ty, n, children}) => {
  const frame = useCurrentFrame();
  if (frame < at || frame > fly + 11) return null;
  const a = pop(frame, at, {damping: 11, stiffness: 170, mass: 0.6});
  const g = interpolate(frame, [fly, fly + 11], [0, 1], {...clamp, easing: Easing.bezier(0.5, 0, 0.9, 0.5)});
  const bob = Math.sin((frame + n * 31) / 20) * 6 * (1 - g);
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y, width: w, height: h, zIndex: 5 + n,
        translate: `${(tx - x - w / 2) * g}px ${(ty - y - h / 2) * g + (1 - a) * 140 + bob - 60 * Math.sin(g * Math.PI)}px`,
        rotate: `${r * (1 - g) + (1 - a) * 14 + g * 30}deg`, scale: String((0.5 + 0.5 * a) * (1 - 0.78 * g)), opacity: Math.min(1, a * 3) * (1 - Math.max(0, g - 0.8) * 5),
      }}
    >
      {children}
    </div>
  );
};

const DROP_W = 860;
/** The site's own drop box. It bumps when a file lands, then turns into a progress bar. */
export const DropZone: React.FC<{at: number; out: number; moveAt: number; y0: number; y1: number; lands: number[]; busyAt: number; title: string; sub: string; busy: string}> = ({at, out, moveAt, y0, y1, lands, busyAt, title, sub, busy: busyTitle}) => {
  const frame = useCurrentFrame();
  if (frame < at || frame > out + 8) return null;
  const a = pop(frame, at, {damping: 13});
  const m = pop(frame, moveAt, {damping: 16, stiffness: 120});
  const b = interpolate(frame, [out, out + 8], [0, 1], clamp);
  const bump = lands.reduce((s, f) => (frame >= f ? s + Math.exp(-(frame - f) / 3.5) : s), 0);
  const busy = frame >= busyAt;
  const fill = interpolate(frame, [busyAt, out], [0.06, 1], clamp);
  return (
    <div style={{position: 'absolute', left: (1080 - DROP_W) / 2, top: y0 + (y1 - y0) * m, width: DROP_W, height: 170, zIndex: 3, opacity: Math.min(1, a * 3) * (1 - b), scale: String((0.85 + 0.15 * a) * (1 + 0.05 * Math.min(1.4, bump)) * (1 - 0.4 * b))}}>
      <div style={{width: '100%', height: '100%', boxSizing: 'border-box', background: busy ? C.sun : C.white, border: `5px dashed ${C.ink}`, borderRadius: 34, display: 'flex', alignItems: 'center', gap: 30, padding: '0 36px'}}>
        <div style={{width: 96, height: 96, borderRadius: 26, background: C.lime, border: `5px solid ${C.ink}`, boxShadow: `5px 5px 0 ${C.ink}`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
          {busy ? (
            <Spark size={56} style={{rotate: `${frame * 9}deg`}} />
          ) : (
            <svg width={52} height={52} viewBox="0 0 52 52" style={{translate: `0px ${Math.sin(frame / 5) * 4}px`}}>
              <path d="M26 38 V10 M13 22 L26 9 L39 22 M8 45 H44" fill="none" stroke={C.ink} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          )}
        </div>
        <div style={{flex: 1}}>
          <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 52, letterSpacing: '-0.03em', color: C.ink, whiteSpace: 'nowrap'}}>{busy ? busyTitle : title}</div>
          {busy ? (
            <div style={{marginTop: 14, height: 20, borderRadius: 10, border: `4px solid ${C.ink}`, background: C.white, overflow: 'hidden'}}>
              <div style={{width: `${fill * 100}%`, height: '100%', background: C.coral}} />
            </div>
          ) : (
            <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 36, color: C.ink, opacity: 0.75, marginTop: 4}}>{sub}</div>
          )}
        </div>
      </div>
    </div>
  );
};

/** The product card: logo, tool name, the site's own headline, one line. The drop box sits in its lower part. */
export const ProductCard: React.FC<{at: number; out: number; tool: string; lines: (string | {hi: string})[][]; size: number; hiAt: number; lineAt: number; children: React.ReactNode}> = ({at, out, tool, lines, size, hiAt, lineAt, children}) => {
  const frame = useCurrentFrame();
  const l = pop(frame, lineAt, {damping: 14});
  return (
    <Pop at={at} out={out} x={80} y={372} w={920} h={800} float={0}>
      <Card pad="44px 48px">
        <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
          <Img src={staticFile('img/logo.png')} style={{width: 92, height: 92, borderRadius: 24, border: `5px solid ${C.ink}`, boxShadow: `6px 6px 0 ${C.ink}`}} />
          <div>
            <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 50, letterSpacing: '-0.03em', color: C.ink, lineHeight: 1}}>Archi Studio</div>
            <Label size={24} style={{marginTop: 8, opacity: 0.7}}>{tool}</Label>
          </div>
        </div>
        <div style={{position: 'relative', height: lines.length * size * 1.1 + 26, marginTop: 30}}>
          <Headline ink at={at + 3} y={0} x={0} size={size} hiAt={hiAt} lines={lines} />
        </div>
        <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 42, lineHeight: 1.25, color: C.ink, opacity: Math.min(1, l * 3), translate: `0px ${(1 - l) * 40}px`}}>{children}</div>
      </Card>
    </Pop>
  );
};

/** Small, quiet sounds on the beats: a pop when a card lands, a tick, a chime on the reveal. */
export const Sfx: React.FC<{at: number | number[]; name: 'pop' | 'tick' | 'chime'; v?: number}> = ({at, name, v = 0.16}) => (
  <>
    {(Array.isArray(at) ? at : [at]).filter((f) => f >= 0).map((f, n) => (
      <Sequence key={n} from={f} durationInFrames={30} layout="none">
        <Audio src={staticFile(`sfx/${name}.wav`)} volume={v} />
      </Sequence>
    ))}
  </>
);
