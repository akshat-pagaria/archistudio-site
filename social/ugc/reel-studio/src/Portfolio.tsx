import React from 'react';
import {AbsoluteFill, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Audio} from '@remotion/media';
import {Backdrop, BrandChip, Burst, Captions, DropZone, EndCard, Flyer, Headline, Label, Pill, Pop, ProductCard, ReelData, SHIFT, Sfx, clamp, pop, timing} from './kit';
import {BODY, C, DISPLAY, MONO} from './theme';

const FILES = [
  {name: 'studio 1', col: C.lime, land: false},
  {name: 'housing', col: C.coral, land: true},
  {name: 'library', col: C.sun, land: false},
  {name: 'thesis', col: '#C9B8FF', land: false},
  {name: 'pavilion', col: '#9AD8FF', land: true},
  {name: 'school', col: '#FFB3C7', land: false},
  {name: 'museum', col: '#A8E6C1', land: true},
  {name: 'tower', col: '#FFA94D', land: false},
  {name: 'house', col: '#F2DDBE', land: false},
  {name: 'campus', col: '#B9C7FF', land: true},
];
const ROT = [-5, 3, -2, 6, -4, 4, -6, 2, 5, -3];

/** One project's own PDF: every one a different shape and colour. */
const PdfPage: React.FC<{n: number; pulse?: number}> = ({n, pulse = 0}) => {
  const f = FILES[n];
  const w = f.land ? 176 : 148;
  const h = f.land ? 148 : 190;
  return (
    <div style={{width: w, height: h, boxSizing: 'border-box', background: C.white, border: `4px solid ${C.ink}`, borderRadius: 14, boxShadow: `6px 6px 0 ${C.ink}`, overflow: 'hidden', display: 'flex', flexDirection: 'column', scale: String(1 + 0.1 * pulse)}}>
      <div style={{flex: 1, background: f.col, borderBottom: `4px solid ${C.ink}`, position: 'relative'}}>
        <div style={{position: 'absolute', right: 8, top: 8, background: pulse > 0.3 ? C.ink : C.white, color: pulse > 0.3 ? C.white : C.ink, border: `3px solid ${C.ink}`, borderRadius: 8, padding: '1px 7px', fontFamily: MONO, fontWeight: 700, fontSize: 19}}>PDF</div>
      </div>
      <div style={{padding: '7px 10px 9px', fontFamily: BODY, fontWeight: 700, fontSize: 25, letterSpacing: '-0.02em', color: C.ink, whiteSpace: 'nowrap'}}>{f.name}</div>
    </div>
  );
};

const CELL_W = 184;
const GRID_X = 80;
const gridPos = (n: number) => {
  const f = FILES[n];
  const w = f.land ? 176 : 148;
  const h = f.land ? 148 : 190;
  const col = n % 5;
  const row = Math.floor(n / 5);
  return {x: GRID_X + col * CELL_W + (CELL_W - w) / 2, y: 600 + row * 252 + (200 - h) / 2 + (col % 2 ? 16 : 0), w, h};
};

/** Ten loose PDFs pop up one by one, then gather into one pile. */
const LooseFile: React.FC<{n: number; at: number; waveAt: number; gather: number; gone: number}> = ({n, at, waveAt, gather, gone}) => {
  const frame = useCurrentFrame();
  if (frame < at || frame > gone + 6) return null;
  const p = gridPos(n);
  const a = pop(frame, at, {damping: 10, stiffness: 190, mass: 0.55});
  const g = pop(frame, gather + n, {damping: 15, stiffness: 130, mass: 0.8});
  const wv = Math.max(0, Math.sin(((frame - waveAt - n * 2) / 9) * Math.PI)) * (frame >= waveAt + n * 2 && frame < waveAt + n * 2 + 9 ? 1 : 0);
  const bob = Math.sin((frame + n * 29) / 21) * 5 * (1 - g);
  const tx = 540 - p.w / 2 + ((n * 37) % 40) - 20;
  const ty = 790 - p.h / 2 + ((n * 23) % 30) - 15;
  const fade = interpolate(frame, [gone, gone + 6], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: p.x, top: p.y, zIndex: 5 + n, translate: `${(tx - p.x) * g}px ${(ty - p.y) * g + (1 - a) * 120 + bob}px`, rotate: `${ROT[n] * (1 - 0.6 * g) + (1 - a) * 16}deg`, scale: String(0.4 + 0.6 * a), opacity: Math.min(1, a * 3) * fade}}>
      <PdfPage n={n} pulse={wv} />
    </div>
  );
};

/** The finished book: the same ten colours, now lined up on one cover. */
const Book: React.FC<{w: number; tag?: boolean}> = ({w}) => {
  const h = Math.round((w * 210) / 297);
  const u = w / 560;
  return (
    <div style={{width: w, height: h, boxSizing: 'border-box', background: C.cream, border: `5px solid ${C.ink}`, borderRadius: 18 * u, boxShadow: `${12 * u}px ${12 * u}px 0 ${C.ink}`, overflow: 'hidden', display: 'flex', flexDirection: 'column'}}>
      <div style={{flex: 1, display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gridTemplateRows: 'repeat(2, 1fr)', borderBottom: `5px solid ${C.ink}`}}>
        {FILES.map((f, n) => (
          <div key={n} style={{background: f.col, borderRight: n % 5 < 4 ? `4px solid ${C.ink}` : 'none', borderBottom: n < 5 ? `4px solid ${C.ink}` : 'none'}} />
        ))}
      </div>
      <div style={{padding: `${14 * u}px ${24 * u}px ${18 * u}px`, display: 'flex', alignItems: 'baseline', justifyContent: 'space-between'}}>
        <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 62 * u, letterSpacing: '-0.04em', color: C.ink, lineHeight: 1}}>Portfolio</div>
        <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 19 * u, letterSpacing: '0.09em', color: C.ink, opacity: 0.7}}>YOUR NAME · 2027</div>
      </div>
    </div>
  );
};

const DEST = [
  {t: 'Interviews', x: 96, bg: C.sun},
  {t: 'Jobs', x: 478, bg: C.lime},
  {t: 'Colleges', x: 716, bg: C.cream},
];
const CLUSTER = [
  {n: 1, x: 110, y: 420, r: -6},
  {n: 2, x: 372, y: 392, r: 4},
  {n: 4, x: 590, y: 430, r: -3},
  {n: 7, x: 826, y: 404, r: 6},
  {n: 6, x: 232, y: 660, r: 5},
  {n: 3, x: 500, y: 650, r: -5},
  {n: 9, x: 720, y: 676, r: 3},
];

export const PortfolioReel: React.FC<{data: ReelData; dir: string}> = ({data, dir}) => {
  const frame = useCurrentFrame();
  const T = timing(data);
  const NEED = T.seg(1); // "and you want to compile them together..."
  const TOOL = T.seg(4); // "we've also created an AI portfolio generator"
  const SEND = T.seg(5); // "you send us the file, you drop it here..."
  const END = T.end;
  const HOLD = 26; // the finished book stays a moment after the last word
  const gather = T.f(54) - 2;
  const bookAt = T.f(56) - 1;
  const sendAt = T.f(61);
  const needOut = TOOL - 5;
  const up = pop(frame, sendAt, {damping: 15, stiffness: 120});

  const fly0 = T.f(90) - 2;
  const lands = CLUSTER.map((_, n) => fly0 + n * 3 + 10);
  const dropY = 1100;
  const GET = T.f(99) + 2;
  const book = pop(frame, GET, {damping: 13, stiffness: 110, mass: 0.9});
  const endAt = END + HOLD;
  const outB = interpolate(frame, [endAt - 4, endAt + 5], [0, 1], clamp);
  const BW2 = 760;
  const BH2 = Math.round((BW2 * 210) / 297);
  const BX2 = (1080 - BW2) / 2;
  const BY2 = 400;

  return (
    <AbsoluteFill style={{background: C.ink}}>
      <Backdrop src={`${dir}/bg.mp4`} />
      <BrandChip out={endAt - 4} />

      {/* 1. ten projects, ten PDFs */}
      <Headline at={0} out={NEED - 6} y={318} size={100} hiAt={T.f(43) - 2} lines={[['10 projects.'], [{hi: '10 separate PDFs.'}]]} />
      {FILES.map((_, n) => (
        <LooseFile key={n} n={n} at={5 + n * 3} waveAt={T.f(43)} gather={gather} gone={bookAt + 3} />
      ))}

      {/* 2. you need one, to send */}
      <Headline at={NEED} out={needOut} y={318} size={100} hiAt={T.f(56)} lines={[['You need'], [{hi: 'one portfolio.'}]]} />
      <Pop at={bookAt} out={needOut} x={260} y={612 - 40 * up} w={560} rot={-2} seed={3} z={30} exit="shrink">
        <Book w={560} />
      </Pop>
      <Burst at={bookAt + 1} x={540} y={800} n={10} r={420} />
      {frame >= sendAt && frame < needOut + 8 && (
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, zIndex: 20, opacity: 1 - interpolate(frame, [needOut, needOut + 8], [0, 1], clamp)}}>
          {DEST.map((d, n) => {
            const at = [T.f(65), T.f(67), T.f(69)][n] - 8;
            const draw = interpolate(frame, [at, at + 9], [0, 1], {...clamp, easing: SHIFT});
            const ex = d.x + [150, 86, 126][n];
            const path = `M540 990 C540 1070 ${ex} 1040 ${ex} 1118`;
            return (
              <g key={n} opacity={draw > 0 ? 1 : 0}>
                <path d={path} fill="none" stroke={C.ink} strokeWidth={15} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
                <path d={path} fill="none" stroke={C.cream} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
              </g>
            );
          })}
        </svg>
      )}
      {DEST.map((d, n) => (
        <Pop key={n} at={[T.f(65), T.f(67), T.f(69)][n]} out={needOut} x={d.x} y={1122} rot={[-3, 2, -2][n]} seed={20 + n} float={3} z={31}>
          <Pill bg={d.bg} size={50} style={{fontFamily: DISPLAY, fontWeight: 800, letterSpacing: '-0.03em'}}>{d.t}</Pill>
        </Pop>
      ))}

      {/* 3. the tool */}
      <ProductCard at={TOOL - 2} out={SEND - 6} tool="AI portfolio generator" size={88} hiAt={T.f(17)} lineAt={TOOL + 8} lines={[['Your studio work.'], ['Laid out as a'], [{hi: 'portfolio.'}]]}>
        Up to <b>150 files</b> in. One book out.
      </ProductCard>
      <DropZone at={TOOL + 12} out={GET} moveAt={SEND - 4} y0={954} y1={dropY} lands={[T.f(17), ...lands]} busyAt={lands[lands.length - 1] + 2} title="Drop your files here" sub="one payment, $14.49" busy="Making your portfolio" />

      {/* 4. files in, pay once */}
      {CLUSTER.map((c, k) => {
        const f = FILES[c.n];
        return (
          <Flyer key={k} at={SEND + 1 + k * 2} fly={fly0 + k * 3} x={c.x} y={c.y} w={f.land ? 176 : 148} h={f.land ? 148 : 190} r={c.r} tx={540} ty={dropY + 85} n={k}>
            <PdfPage n={c.n} />
          </Flyer>
        );
      })}
      <Pop at={T.f(88)} out={fly0 + 4} x={0} y={890} w={1080} float={3} rot={-1} seed={4} style={{display: 'flex', justifyContent: 'center'}}>
        <Pill mono size={30} bg={C.cream}>your files · as messy as they are</Pill>
      </Pop>
      <Pop at={T.f(94)} out={GET - 3} x={0} y={610} w={1080} rot={-2} seed={9} float={4} style={{display: 'flex', justifyContent: 'center'}}>
        <div style={{background: C.sun, border: `5px solid ${C.ink}`, borderRadius: 40, boxShadow: `12px 12px 0 ${C.ink}`, padding: '26px 56px 30px', textAlign: 'center'}}>
          <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 150, letterSpacing: '-0.05em', color: C.ink, lineHeight: 1}}>$14.49</div>
          <Label size={28} style={{marginTop: 10}}>one payment · no subscription</Label>
        </div>
      </Pop>

      {/* 5. the book is out */}
      {frame >= GET && frame < endAt + 6 && (
        <div style={{position: 'absolute', left: BX2, top: BY2, width: BW2, height: BH2, zIndex: 20, translate: `0px ${(1 - book) * (dropY + 85 - BY2 - BH2 / 2) + Math.sin(frame / 26) * 5}px`, rotate: `${-2 - (1 - book) * 10}deg`, scale: String((0.1 + 0.9 * book) * (1 - 0.2 * outB)), opacity: 1 - outB}}>
          {[1, 0].map((k) => {
            const fan = pop(frame, GET + 10 + k * 4, {damping: 13});
            return <div key={k} style={{position: 'absolute', inset: 0, background: C.white, border: `5px solid ${C.ink}`, borderRadius: 24, rotate: `${fan * (k ? 7 : 3.5)}deg`, translate: `${fan * (k ? 34 : 18)}px ${fan * (k ? -26 : -12)}px`}} />;
          })}
          <div style={{position: 'absolute', inset: 0}}>
            <Book w={BW2} />
          </div>
        </div>
      )}
      <Burst at={GET + 3} x={540} y={BY2 + BH2 / 2} />
      <Pop at={T.f(101)} out={endAt - 5} x={BX2 - 30} y={BY2 - 62} rot={-3} float={2} seed={5} z={22}>
        <Pill mono size={30}>your portfolio · 3 PDFs</Pill>
      </Pop>
      {[
        {t: 'Screen PDF', x: 96, y: 1010, bg: C.cream, r: -2},
        {t: 'Print PDF with bleed', x: 420, y: 1016, bg: C.sun, r: 1.5},
        {t: '5-page work sample', x: 110, y: 1118, bg: C.lime, r: 1.5},
        {t: 'in 5–10 min', x: 600, y: 1124, bg: C.cream, r: -2},
      ].map((c, n) => (
        <Pop key={n} at={T.f(101) + 4 + n * 4} out={endAt - 5} x={c.x} y={c.y} rot={c.r} float={3} seed={30 + n} z={22}>
          <Pill size={36} bg={c.bg}>{c.t}</Pill>
        </Pop>
      ))}

      <Sfx name="pop" at={[bookAt, T.f(65), T.f(67), T.f(69), TOOL - 2, SEND + 1, T.f(94), endAt]} />
      <Sfx name="tick" at={[...FILES.map((_, n) => 5 + n * 3), ...lands]} v={0.1} />
      <Sfx name="chime" at={GET + 2} v={0.2} />
      <Captions data={data} />
      <EndCard at={endAt} size={80} title={['Your studio work.', 'Laid out as a portfolio.']} url="archistudioai.com/portfolio-builder" line={"Three PDFs in 5–10 minutes.\nOne payment, $14.49."} fine="Full refund if we can't make it" art={<Book w={330} />} />
      <Audio src={staticFile(`${dir}/voice.m4a`)} />
    </AbsoluteFill>
  );
};
