import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Audio} from '@remotion/media';
import {Backdrop, BrandChip, Burst, Captions, Card, DropZone, EndCard, Flyer, Headline, Label, Pill, Pop, ProductCard, ReelData, Sfx, clamp, pop, timing} from './kit';
import {BODY, C, DISPLAY} from './theme';

const TODO = ['Line up every drawing', 'Fix the title block', 'Write the captions', 'Build the jury deck'];

/** The night-before list. In `done` mode each row is ticked off, one after another. */
const TodoCard: React.FC<{at: number; out: number; y: number; done?: boolean; stampAt?: number}> = ({at, out, y, done, stampAt}) => {
  const frame = useCurrentFrame();
  return (
    <Pop at={at} out={out} x={90} y={y} w={900} h={640} rot={-1.5} seed={1} exit="shrink">
      <Card pad="40px 44px">
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 22}}>
          <Label size={27}>{done ? 'Archi Studio does this' : '11:48 pm · still to do'}</Label>
          <div style={{width: 22, height: 22, borderRadius: 11, background: done ? C.lime : C.coral, border: `4px solid ${C.ink}`}} />
        </div>
        {TODO.map((txt, n) => {
          const a = done ? 1 : pop(frame, at + 5 + n * 3, {damping: 14});
          const tk = done ? pop(frame, at + 9 + n * 6, {damping: 10, stiffness: 220, mass: 0.5}) : 0;
          const strike = done ? interpolate(frame, [at + 10 + n * 6, at + 18 + n * 6], [0, 1], clamp) : 0;
          return (
            <div key={n} style={{display: 'flex', alignItems: 'center', gap: 28, height: 118, borderTop: n ? `3px dashed rgba(27,26,23,0.22)` : 'none', opacity: Math.min(1, a * 3), translate: `${(1 - a) * 80}px 0px`}}>
              <div style={{width: 70, height: 70, borderRadius: 20, border: `5px solid ${C.ink}`, background: tk > 0.05 ? C.lime : C.white, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0, scale: String(1 + 0.18 * Math.sin(Math.min(1, tk) * Math.PI))}}>
                <svg width={44} height={44} viewBox="0 0 44 44" style={{opacity: tk > 0.05 ? 1 : 0}}>
                  <path d="M8 23 L18 33 L37 11" fill="none" stroke={C.ink} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={50} strokeDashoffset={50 * (1 - Math.min(1, tk))} />
                </svg>
              </div>
              <div style={{position: 'relative', fontFamily: BODY, fontWeight: 700, fontSize: 52, letterSpacing: '-0.02em', color: C.ink, opacity: 1 - 0.45 * strike, whiteSpace: 'nowrap'}}>
                {txt}
                <div style={{position: 'absolute', left: -6, right: -6, top: '54%', height: 6, borderRadius: 3, background: C.ink, scale: `${strike} 1`, transformOrigin: '0% 50%'}} />
              </div>
            </div>
          );
        })}
      </Card>
      {stampAt !== undefined && frame >= stampAt && (
        <div style={{position: 'absolute', right: -22, bottom: -34, rotate: '-7deg', transformOrigin: '100% 100%', scale: String(1.7 - 0.7 * pop(frame, stampAt, {damping: 13, stiffness: 240, mass: 0.5})), opacity: Math.min(1, (frame - stampAt + 1) / 2)}}>
          <div style={{background: C.coral, border: `5px solid ${C.ink}`, borderRadius: 22, boxShadow: `7px 7px 0 ${C.ink}`, padding: '14px 30px', fontFamily: DISPLAY, fontWeight: 800, fontSize: 50, letterSpacing: '-0.02em', color: C.cream, whiteSpace: 'nowrap'}}>
            none of it is design
          </div>
        </div>
      )}
    </Pop>
  );
};

const SHEETS = [
  {src: 'img/raw-6.jpg', x: 86, y: 372, r: -5},
  {src: 'img/raw-3.jpg', x: 404, y: 352, r: 3},
  {src: 'img/raw-4.jpg', x: 716, y: 380, r: -2},
  {src: 'img/raw-1.jpg', x: 104, y: 612, r: 4},
  {src: 'img/raw-5.jpg', x: 410, y: 632, r: -3},
  {src: 'img/sk2.jpg', x: 712, y: 606, r: 5},
];
const SW = 284;
const SH = 204;

/** Loose sheets pop up, then fall one by one into the drop box. */
const Sheet: React.FC<{n: number; at: number; fly: number; tx: number; ty: number}> = ({n, at, fly, tx, ty}) => {
  const s = SHEETS[n];
  return (
    <Flyer at={at} fly={fly} x={s.x} y={s.y} w={SW} h={SH} r={s.r} tx={tx} ty={ty} n={n}>
      <div style={{width: '100%', height: '100%', boxSizing: 'border-box', background: C.white, border: `4px solid ${C.ink}`, borderRadius: 14, boxShadow: `7px 7px 0 ${C.ink}`, overflow: 'hidden'}}>
        <Img src={staticFile(s.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </div>
      <div style={{position: 'absolute', left: SW / 2 - 46, top: -16, width: 92, height: 30, background: C.sun, border: `3px solid ${C.ink}`, borderRadius: 5, rotate: `${-s.r * 1.4}deg`, opacity: 0.95}} />
    </Flyer>
  );
};

const BW = 590;
const BH = Math.round((BW * 944) / 688);
const BX = (1080 - BW) / 2;
const BY = 352;

const SAMPLE = [
  {src: 'img/hero.jpg', x: 96, y: 566, w: 888, h: 426, r: -1.5, tag: 'Hero view'},
  {src: 'img/plan.jpg', x: 84, y: 1030, w: 430, h: 214, r: 2, tag: 'Plan'},
  {src: 'img/section.jpg', x: 566, y: 1036, w: 430, h: 214, r: -2, tag: 'Section'},
];

export const BoardReel: React.FC<{data: ReelData; dir: string; short?: boolean}> = ({data, dir, short}) => {
  const frame = useCurrentFrame();
  const T = timing(data);
  // beats: problem, (built), how, (focus), (proof), end card
  const BUILT = short ? -1 : T.seg(1);
  const HOW = short ? T.seg(1) : T.seg(2);
  const FOCUS = short ? -1 : T.seg(3);
  const PROOF = short ? -1 : T.seg(4);
  const END = T.end;
  const problemOut = (short ? HOW : BUILT) - 5;
  const howOut = (short ? END : FOCUS) - 4;

  const dropAt = short ? HOW - 2 : BUILT + 12;
  const fly0 = T.f(120) - 2;
  const lands = SHEETS.map((_, n) => fly0 + n * 3 + 10);
  const GET = T.f(124) - 2;
  const dropY = 1100;
  const board = pop(frame, GET, {damping: 13, stiffness: 110, mass: 0.9});
  const boardOut = interpolate(frame, [howOut, howOut + 9], [0, 1], clamp);

  return (
    <AbsoluteFill style={{background: C.ink}}>
      <Backdrop src={`${dir}/bg.mp4`} />
      <BrandChip out={END - 4} />

      {/* 1. the problem */}
      <Headline at={0} out={problemOut} y={318} size={100} hiAt={9} lines={[['Jury is tomorrow.'], ['Still doing ', {hi: 'layout?'}]]} />
      <TodoCard at={5} out={problemOut} y={612} stampAt={T.f(100) + 2} />

      {/* 2. so I built this */}
      {!short && (
        <ProductCard at={BUILT - 2} out={HOW - 6} tool="AI board generator" size={96} hiAt={T.f(11)} lineAt={BUILT + 8} lines={[['Messy drawings.'], [{hi: 'Jury-ready board.'}]]}>
          Made by an architect,
          <br />
          for <b>architecture students.</b>
        </ProductCard>
      )}
      <DropZone at={dropAt} out={GET} moveAt={HOW - 4} y0={short ? dropY : 954} y1={dropY} lands={short ? lands : [T.f(14), T.f(16), ...lands]} busyAt={lands[5] + 2} title="Drop your sheets here" sub="pay once, from $6.49" busy="Making your board" />

      {/* 3. drawings in, board out */}
      {SHEETS.map((_, n) => (
        <Sheet key={n} n={n} at={HOW + 2 + n * 3} fly={fly0 + n * 3} tx={540} ty={dropY + 85} />
      ))}
      <Pop at={T.f(117)} out={fly0 + 6} x={0} y={870} w={1080} float={3} rot={-1} seed={4} style={{display: 'flex', justifyContent: 'center'}}>
        <Pill mono size={30} bg={C.cream}>your drawings · any stage</Pill>
      </Pop>
      {frame >= GET && frame < howOut + 10 && (
        <div style={{position: 'absolute', left: BX, top: BY, width: BW, height: BH, zIndex: 20, translate: `${-140 * boardOut}px ${(1 - board) * (dropY + 85 - BY - BH / 2) + Math.sin(frame / 26) * 5}px`, rotate: `${-1.5 - (1 - board) * 10 - 6 * boardOut}deg`, scale: String((0.1 + 0.9 * board) * (1 + 0.00035 * Math.max(0, frame - GET - 20)) * (1 - 0.3 * boardOut)), opacity: 1 - boardOut}}>
          <div style={{width: '100%', height: '100%', boxSizing: 'border-box', background: C.white, border: `5px solid ${C.ink}`, borderRadius: 22, boxShadow: `14px 14px 0 ${C.ink}`, overflow: 'hidden'}}>
            <Img src={staticFile('img/board.png')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top'}} />
          </div>
        </div>
      )}
      <Burst at={GET + 3} x={540} y={BY + BH / 2} />
      <Pop at={T.f(127)} out={howOut} x={BX + BW - 400} y={BY - 58} rot={3} float={2} seed={5} z={22}>
        <Pill mono size={30}>A1 board · jury-ready</Pill>
      </Pop>
      <Pop at={T.f(129)} out={howOut} x={84} y={1212} rot={-2} float={3} seed={6} z={22}>
        <Pill size={36} bg={C.sun}>+ 10–15 slide jury deck</Pill>
      </Pop>
      <Pop at={T.f(130)} out={howOut} x={640} y={1218} rot={2} float={3} seed={7} z={22}>
        <Pill size={36} bg={C.cream}>in about 5–7 min</Pill>
      </Pop>

      {/* 4. you keep designing */}
      {!short && <TodoCard at={FOCUS} out={PROOF - 5} y={372} done />}
      {!short && (
        <Pop at={T.f(76) - 2} out={PROOF - 5} x={0} y={1070} w={1080} rot={-2} seed={8} float={4} style={{display: 'flex', justifyContent: 'center'}}>
          <div style={{background: C.sun, border: `5px solid ${C.ink}`, borderRadius: 34, boxShadow: `10px 10px 0 ${C.ink}`, padding: '22px 46px', fontFamily: DISPLAY, fontWeight: 800, fontSize: 88, letterSpacing: '-0.035em', color: C.ink, whiteSpace: 'nowrap', scale: String(1 + 0.08 * Math.sin(Math.min(1, pop(frame, T.f(77), {damping: 9})) * Math.PI))}}>
            You just design.
          </div>
        </Pop>
      )}

      {/* 5. proof */}
      {!short && <Headline at={PROOF} out={END - 5} y={318} size={100} hiAt={PROOF + 8} lines={[['Already making'], [{hi: 'real boards.'}]]} />}
      {!short &&
        SAMPLE.map((s, n) => (
          <Pop key={n} at={PROOF + 6 + n * 4} out={END - 5} x={s.x} y={s.y} w={s.w} h={s.h} rot={s.r} seed={10 + n} float={4}>
            <div style={{width: '100%', height: '100%', boxSizing: 'border-box', background: C.white, border: `5px solid ${C.ink}`, borderRadius: 22, boxShadow: `10px 10px 0 ${C.ink}`, overflow: 'hidden'}}>
              <Img src={staticFile(s.src)} style={{width: '100%', height: '100%', objectFit: 'cover', scale: String(1.02 + 0.0006 * Math.max(0, frame - PROOF))}} />
            </div>
            <Pill mono size={25} bg={n ? C.cream : C.lime} style={{position: 'absolute', left: -14, top: -24, boxShadow: `4px 4px 0 ${C.ink}`, borderWidth: 3}}>{s.tag}</Pill>
          </Pop>
        ))}
      {!short && (
        <Pop at={PROOF + 22} out={END - 5} x={0} y={1276} w={1080} float={0} dy={30} style={{display: 'flex', justifyContent: 'center'}}>
          <Label size={24} color={C.cream} style={{textShadow: `2px 2px 0 ${C.ink}`}}>Sample · a student's project, shared with permission</Label>
        </Pop>
      )}

      <Sfx name="pop" at={[5, T.f(100) + 2, short ? -1 : BUILT - 2, HOW + 2, short ? -1 : FOCUS, short ? -1 : T.f(76) - 2, short ? -1 : PROOF + 6, END - 3]} />
      <Sfx name="tick" at={[...lands, ...(short ? [] : [0, 1, 2, 3].map((n) => FOCUS + 9 + n * 6))]} v={0.12} />
      <Sfx name="chime" at={GET + 2} v={0.2} />
      <Captions data={data} />
      <EndCard at={END - 3} title={['Messy drawings.', 'Jury-ready board.']} url="archistudioai.com" line="A1 board + jury deck. Pay once, from $6.49." fine="One free redo, or your money back in 7 days"
        art={
          <div style={{width: 250, height: 343, boxSizing: 'border-box', background: C.white, border: `5px solid ${C.ink}`, borderRadius: 14, boxShadow: `10px 10px 0 ${C.ink}`, overflow: 'hidden'}}>
            <Img src={staticFile('img/board.png')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top'}} />
          </div>
        }
      />
      <Audio src={staticFile(`${dir}/voice.m4a`)} />
    </AbsoluteFill>
  );
};
