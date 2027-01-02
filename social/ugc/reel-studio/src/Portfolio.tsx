import React from 'react';
import {AbsoluteFill, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Audio} from '@remotion/media';
import {Captions, DropZone, EndCard, Flyer, Footage, Headline, Label, Pill, Pop, ReelData, SHELF, SHIFT, Sfx, TOP, clamp, pop, timing} from './kit';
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

const size = (n: number) => (FILES[n].land ? {w: 152, h: 116} : {w: 122, h: 138});

/** One project's own PDF: every one a different shape and colour. */
const PdfPage: React.FC<{n: number; pulse?: number}> = ({n, pulse = 0}) => {
  const f = FILES[n];
  return (
    <div style={{width: size(n).w, height: size(n).h, boxSizing: 'border-box', background: C.white, border: `4px solid ${C.ink}`, borderRadius: 12, boxShadow: `5px 5px 0 ${C.ink}`, overflow: 'hidden', display: 'flex', flexDirection: 'column', scale: String(1 + 0.1 * pulse)}}>
      <div style={{flex: 1, background: f.col, borderBottom: `4px solid ${C.ink}`, position: 'relative'}}>
        <div style={{position: 'absolute', right: 6, top: 6, background: pulse > 0.3 ? C.ink : C.white, color: pulse > 0.3 ? C.white : C.ink, border: `3px solid ${C.ink}`, borderRadius: 7, padding: '0 6px', fontFamily: MONO, fontWeight: 700, fontSize: 18}}>PDF</div>
      </div>
      <div style={{padding: '3px 9px 5px', fontFamily: BODY, fontWeight: 700, fontSize: 24, letterSpacing: '-0.02em', color: C.ink, whiteSpace: 'nowrap'}}>{f.name}</div>
    </div>
  );
};

const CELL_W = 180;
const gridPos = (n: number) => {
  const {w, h} = size(n);
  const col = n % 5;
  return {x: SHELF.x + col * CELL_W + (CELL_W - w) / 2, y: SHELF.y - 4 + Math.floor(n / 5) * 152 + (138 - h) / 2 + (col % 2 ? 6 : 0), w, h};
};
const BOOK_W = 404;
const BOOK_H = Math.round((BOOK_W * 210) / 297);
const BOOK = {x: 84, y: SHELF.y + 2, cx: 84 + BOOK_W / 2, cy: SHELF.y + 2 + BOOK_H / 2};

/** Ten loose PDFs pop up one by one, then gather into one pile. */
const LooseFile: React.FC<{n: number; at: number; waveAt: number; gather: number; gone: number}> = ({n, at, waveAt, gather, gone}) => {
  const frame = useCurrentFrame();
  if (frame < at || frame > gone + 6) return null;
  const p = gridPos(n);
  const a = pop(frame, at, {damping: 10, stiffness: 190, mass: 0.55});
  const g = pop(frame, gather + n, {damping: 15, stiffness: 130, mass: 0.8});
  const wv = Math.max(0, Math.sin(((frame - waveAt - n * 2) / 9) * Math.PI)) * (frame >= waveAt + n * 2 && frame < waveAt + n * 2 + 9 ? 1 : 0);
  const bob = Math.sin((frame + n * 29) / 21) * 3 * (1 - g);
  const tx = BOOK.cx - p.w / 2 + ((n * 37) % 40) - 20;
  const ty = BOOK.cy - p.h / 2 + ((n * 23) % 30) - 15;
  const fade = interpolate(frame, [gone, gone + 6], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: p.x, top: p.y, zIndex: 5 + n, translate: `${(tx - p.x) * g}px ${(ty - p.y) * g + (1 - a) * 90 + bob}px`, rotate: `${ROT[n] * 0.6 * (1 - 0.6 * g) + (1 - a) * 16}deg`, scale: String(0.4 + 0.6 * a), opacity: Math.min(1, a * 3) * fade}}>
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
  {t: 'Interviews', bg: C.sun},
  {t: 'Jobs', bg: C.lime},
  {t: 'Colleges', bg: C.cream},
];
const DEST_X = 632;
const destY = (n: number) => SHELF.y + n * 104;
const ROW = [1, 2, 4, 7, 6, 3];

export const PortfolioReel: React.FC<{data: ReelData; dir: string}> = ({data, dir}) => {
  const frame = useCurrentFrame();
  const T = timing(data);
  const NEED = T.seg(1); // "and you want to compile them together..."
  const TOOL = T.seg(4); // "we've also created an AI portfolio generator"
  const SEND = T.seg(5); // "you send us the file, you drop it here..."
  const HOLD = 26; // the finished book stays a moment after the last word
  const gather = T.f(54) - 2;
  const bookAt = T.f(56) - 1;
  const needOut = TOOL - 5;

  const fly0 = T.f(90) - 2;
  const lands = ROW.map((_, n) => fly0 + n * 3 + 10);
  const dropY = SHELF.y + 146;
  const GET = T.f(99) + 2;
  const book = pop(frame, GET, {damping: 13, stiffness: 110, mass: 0.9});
  const endAt = T.end + HOLD;
  const outB = interpolate(frame, [endAt - 4, endAt + 5], [0, 1], clamp);

  return (
    <AbsoluteFill style={{background: C.ink}}>
      <Footage src={`${dir}/bg.mp4`} />

      {/* 1. ten projects, ten PDFs */}
      <Headline at={0} out={NEED - 6} y={TOP} size={84} hiAt={T.f(43) - 2} lines={[['10 projects.'], [{hi: '10 separate PDFs.'}]]} />
      {FILES.map((_, n) => (
        <LooseFile key={n} n={n} at={-11 + n * 3} waveAt={T.f(43)} gather={gather} gone={bookAt + 3} />
      ))}

      {/* 2. you need one, to send */}
      <Headline at={NEED} out={needOut} y={TOP} size={84} hiAt={T.f(56)} lines={[['You need'], [{hi: 'one portfolio.'}]]} />
      <Pop at={bookAt} out={needOut} x={BOOK.x} y={BOOK.y} w={BOOK_W} rot={-2} seed={3} z={30} float={3} exit="shrink">
        <Book w={BOOK_W} />
      </Pop>
      {frame >= T.f(61) && frame < needOut + 8 && (
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, zIndex: 20, opacity: 1 - interpolate(frame, [needOut, needOut + 8], [0, 1], clamp)}}>
          {DEST.map((d, n) => {
            const at = [T.f(65), T.f(67), T.f(68)][n] - 8;
            const draw = interpolate(frame, [at, at + 9], [0, 1], {...clamp, easing: SHIFT});
            const x0 = BOOK.x + BOOK_W - 10;
            const ey = destY(n) + 42;
            const path = `M${x0} ${BOOK.cy} C${x0 + 80} ${BOOK.cy} ${DEST_X - 90} ${ey} ${DEST_X + 6} ${ey}`;
            return (
              <g key={n} opacity={draw > 0 ? 1 : 0}>
                <path d={path} fill="none" stroke={C.ink} strokeWidth={16} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
                <path d={path} fill="none" stroke={C.cream} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
              </g>
            );
          })}
        </svg>
      )}
      {DEST.map((d, n) => (
        <Pop key={n} at={[T.f(65), T.f(67), T.f(68)][n]} out={needOut} x={DEST_X} y={destY(n)} rot={[-2, 1.5, -1.5][n]} seed={20 + n} float={2} z={31}>
          <Pill bg={d.bg} size={48} style={{fontFamily: DISPLAY, fontWeight: 800, letterSpacing: '-0.03em'}}>{d.t}</Pill>
        </Pop>
      ))}

      {/* 3. the tool */}
      <Headline at={TOOL} out={SEND - 6} y={TOP} size={84} hiAt={T.f(17)} lines={[['So we made an AI'], [{hi: 'portfolio generator.'}]]} />
      <DropZone at={TOOL + 4} out={GET} moveAt={SEND - 4} y0={SHELF.y} y1={dropY} lands={[T.f(17), ...lands]} busyAt={lands[lands.length - 1] + 2} title="Drop your files here" sub="one payment, $14.49" busy="Making your portfolio" />
      <Pop at={T.f(16)} out={SEND - 7} x={SHELF.x} y={SHELF.y + 182} rot={-1.5} float={3} seed={2}>
        <Pill size={38} bg={C.sun}>up to 150 files in</Pill>
      </Pop>
      <Pop at={T.f(18)} out={SEND - 7} x={504} y={SHELF.y + 188} rot={1.5} float={3} seed={3}>
        <Pill size={38} bg={C.lime}>one book out</Pill>
      </Pop>

      {/* 4. files in, pay once */}
      <Headline at={SEND} out={GET - 5} y={TOP} size={84} hiAt={T.f(94)} lines={[['Drop your files.'], [{hi: 'Pay once.'}]]} />
      {ROW.map((n, k) => (
        <Flyer key={k} at={SEND + 1 + k * 2} fly={fly0 + k * 3} x={SHELF.x + k * 151 + (150 - size(n).w) / 2} y={SHELF.y - 10 + (138 - size(n).h) / 2} w={size(n).w} h={size(n).h} r={ROT[n] * 0.7} tx={510} ty={dropY + 73} n={k}>
          <PdfPage n={n} />
        </Flyer>
      ))}
      <Pop at={T.f(94)} out={GET - 3} x={SHELF.x} y={SHELF.y - 8} w={SHELF.w} rot={-1} seed={9} float={2} style={{display: 'flex', justifyContent: 'center'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 30, background: C.sun, border: `5px solid ${C.ink}`, borderRadius: 30, boxShadow: `9px 9px 0 ${C.ink}`, padding: '8px 38px 12px'}}>
          <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 104, letterSpacing: '-0.05em', color: C.ink, lineHeight: 1}}>$14.49</div>
          <div>
            <Label size={28}>one payment</Label>
            <Label size={28} style={{marginTop: 4}}>no subscription</Label>
          </div>
        </div>
      </Pop>

      {/* 5. the book is out */}
      <Headline at={GET} out={endAt - 5} y={TOP} size={84} hiAt={T.f(101)} lines={[['One complete'], [{hi: 'PDF portfolio.'}]]} />
      {frame >= GET && frame < endAt + 6 && (
        <div style={{position: 'absolute', left: BOOK.x, top: BOOK.y, width: BOOK_W, height: BOOK_H, zIndex: 20, translate: `0px ${(1 - book) * 150 + Math.sin(frame / 26) * 3}px`, rotate: `${-2 - (1 - book) * 10}deg`, scale: String((0.1 + 0.9 * book) * (1 - 0.2 * outB)), opacity: 1 - outB}}>
          {[1, 0].map((k) => {
            const fan = pop(frame, GET + 10 + k * 4, {damping: 13});
            return <div key={k} style={{position: 'absolute', inset: 0, background: C.white, border: `5px solid ${C.ink}`, borderRadius: 14, rotate: `${fan * (k ? 5 : 2.5)}deg`, translate: `${fan * (k ? 18 : 10)}px ${fan * (k ? -8 : -4)}px`}} />;
          })}
          <div style={{position: 'absolute', inset: 0}}>
            <Book w={BOOK_W} />
          </div>
        </div>
      )}
      {[
        {t: 'Screen PDF', bg: C.cream, r: -1.5},
        {t: 'Print PDF with bleed', bg: C.sun, r: 1},
        {t: '5-page work sample', bg: C.lime, r: -1},
        {t: 'in 5–10 min', bg: C.cream, r: 1.5},
      ].map((c, n) => (
        <Pop key={n} at={T.f(101) + 2 + n * 4} out={endAt - 5} x={552} y={SHELF.y - 6 + n * 78} rot={c.r} float={2} seed={30 + n} z={22}>
          <Pill size={33} bg={c.bg}>{c.t}</Pill>
        </Pop>
      ))}

      <Sfx name="pop" at={[bookAt, T.f(65), T.f(67), T.f(68), TOOL + 4, SEND + 1, T.f(94), endAt]} />
      <Sfx name="tick" at={[...FILES.map((_, n) => -11 + n * 3), ...lands]} v={0.1} />
      <Sfx name="chime" at={GET + 2} v={0.2} />
      <Captions data={data} />
      <EndCard at={endAt} size={80} title={['Your studio work.', 'Laid out as a portfolio.']} url="archistudioai.com/portfolio-builder" line={"Three PDFs in 5–10 minutes.\nOne payment, $14.49."} fine="Full refund if we can't make it" art={<Book w={330} />} />
      <Audio src={staticFile(`${dir}/voice.m4a`)} />
    </AbsoluteFill>
  );
};
