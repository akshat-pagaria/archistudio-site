import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Audio} from '@remotion/media';
import {Captions, Card, DropZone, EndCard, Flyer, Footage, Headline, Label, Pill, Pop, ReelData, SHELF, Sfx, TOP, clamp, pop, timing} from './kit';
import {BODY, C, DISPLAY} from './theme';

const TODO = ['Line up every drawing', 'Fix the title block', 'Write the captions', 'Build the jury deck'];

/** The night-before list, two by two, on the keyboard. In `done` mode each row is ticked off, one after another. */
const TodoCard: React.FC<{at: number; out: number; done?: boolean; stampAt?: number}> = ({at, out, done, stampAt}) => {
  const frame = useCurrentFrame();
  return (
    <Pop at={at} out={out} x={SHELF.x} y={SHELF.y} w={SHELF.w} h={256} rot={-1} float={3} seed={1} exit="shrink">
      <Card pad="22px 32px" radius={32} shadow={10}>
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8}}>
          <Label size={25}>{done ? 'Archi Studio does this' : '11:48 pm · still to do'}</Label>
          <div style={{width: 20, height: 20, borderRadius: 10, background: done ? C.lime : C.coral, border: `4px solid ${C.ink}`}} />
        </div>
        <div style={{display: 'grid', gridTemplateColumns: '1.1fr 1fr', columnGap: 10}}>
          {TODO.map((txt, n) => {
            const a = done || at === 0 ? 1 : pop(frame, at + 5 + n * 3, {damping: 14}); // whole on the first frame
            const tk = done ? pop(frame, at + 9 + n * 6, {damping: 10, stiffness: 220, mass: 0.5}) : 0;
            const strike = done ? interpolate(frame, [at + 10 + n * 6, at + 18 + n * 6], [0, 1], clamp) : 0;
            return (
              <div key={n} style={{display: 'flex', alignItems: 'center', gap: 14, height: 78, opacity: Math.min(1, a * 3), translate: `${(1 - a) * 60}px 0px`}}>
                <div style={{width: 50, height: 50, boxSizing: 'border-box', borderRadius: 15, border: `4px solid ${C.ink}`, background: tk > 0.05 ? C.lime : C.white, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0, scale: String(1 + 0.18 * Math.sin(Math.min(1, tk) * Math.PI))}}>
                  <svg width={32} height={32} viewBox="0 0 44 44" style={{opacity: tk > 0.05 ? 1 : 0}}>
                    <path d="M8 23 L18 33 L37 11" fill="none" stroke={C.ink} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={50} strokeDashoffset={50 * (1 - Math.min(1, tk))} />
                  </svg>
                </div>
                <div style={{position: 'relative', fontFamily: BODY, fontWeight: 700, fontSize: 35, letterSpacing: '-0.02em', color: C.ink, opacity: 1 - 0.4 * strike, whiteSpace: 'nowrap'}}>
                  {txt}
                  <div style={{position: 'absolute', left: -4, right: -4, top: '54%', height: 5, borderRadius: 3, background: C.ink, scale: `${strike} 1`, transformOrigin: '0% 50%'}} />
                </div>
              </div>
            );
          })}
        </div>
      </Card>
      {stampAt !== undefined && frame >= stampAt && (
        <div style={{position: 'absolute', right: 20, bottom: -52, rotate: '-3deg', transformOrigin: '100% 100%', scale: String(1.5 - 0.5 * pop(frame, stampAt, {damping: 13, stiffness: 240, mass: 0.5})), opacity: Math.min(1, (frame - stampAt + 1) / 2)}}>
          <div style={{background: C.coral, border: `5px solid ${C.ink}`, borderRadius: 20, boxShadow: `6px 6px 0 ${C.ink}`, padding: '8px 24px 10px', fontFamily: DISPLAY, fontWeight: 800, fontSize: 42, letterSpacing: '-0.02em', color: C.cream, whiteSpace: 'nowrap'}}>
            none of it is design
          </div>
        </div>
      )}
    </Pop>
  );
};

const SHEETS = [
  {src: 'img/raw-6.jpg', r: -4},
  {src: 'img/raw-3.jpg', r: 3},
  {src: 'img/raw-4.jpg', r: -2},
  {src: 'img/raw-1.jpg', r: 4},
  {src: 'img/raw-5.jpg', r: -3},
  {src: 'img/sk2.jpg', r: 4},
];
const SW = 144;
const SH = 112;

/** Loose sheets pop up in a row, then fall one by one into the drop box. */
const Sheet: React.FC<{n: number; at: number; fly: number; ty: number}> = ({n, at, fly, ty}) => (
  <Flyer at={at} fly={fly} x={SHELF.x + n * 151} y={SHELF.y + (n % 2 ? 8 : 0)} w={SW} h={SH} r={SHEETS[n].r} tx={510} ty={ty} n={n}>
    <div style={{width: '100%', height: '100%', boxSizing: 'border-box', background: C.white, border: `4px solid ${C.ink}`, borderRadius: 12, boxShadow: `5px 5px 0 ${C.ink}`, overflow: 'hidden'}}>
      <Img src={staticFile(SHEETS[n].src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </div>
    <div style={{position: 'absolute', left: SW / 2 - 28, top: -10, width: 56, height: 20, background: C.sun, border: `3px solid ${C.ink}`, borderRadius: 4, rotate: `${-SHEETS[n].r * 1.4}deg`}} />
  </Flyer>
);

const BW = 228;
const BH = Math.round((BW * 944) / 688);
const BX = 96;
const BY = SHELF.y - 8;

const SAMPLE = [
  {src: 'img/hero.jpg', r: -1.5, tag: 'Hero view'},
  {src: 'img/plan.jpg', r: 1.5, tag: 'Plan'},
  {src: 'img/section.jpg', r: -1.5, tag: 'Section'},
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

  const fly0 = T.f(120) - 2;
  const lands = SHEETS.map((_, n) => fly0 + n * 3 + 10);
  const GET = T.f(124) - 2;
  const dropY = SHELF.y + 146;
  const board = pop(frame, GET, {damping: 13, stiffness: 110, mass: 0.9});
  const boardOut = interpolate(frame, [howOut, howOut + 9], [0, 1], clamp);

  return (
    <AbsoluteFill style={{background: C.ink}}>
      <Footage src={`${dir}/bg.mp4`} />

      {/* 1. the problem */}
      <Headline at={0} out={problemOut} y={TOP} size={84} hiAt={9} lines={[['Jury is tomorrow.'], ['Still doing ', {hi: 'layout?'}]]} />
      <TodoCard at={0} out={problemOut} stampAt={T.f(100) + 2} />

      {/* 2. so I built this */}
      {!short && <Headline at={BUILT} out={HOW - 6} y={TOP} size={84} hiAt={T.f(11)} lines={[['So I built'], [{hi: 'Archi Studio.'}]]} />}
      <DropZone at={short ? HOW + 3 : BUILT + 4} out={GET} moveAt={HOW - 4} y0={short ? dropY : SHELF.y} y1={dropY} lands={short ? lands : [T.f(14), T.f(16), ...lands]} busyAt={lands[5] + 2} title="Drop your sheets here" sub="pay once, from $6.49" busy="Making your board" />
      {!short && (
        <>
          <Pop at={T.f(11)} out={HOW - 7} x={SHELF.x} y={SHELF.y + 182} rot={-1.5} float={3} seed={2}>
            <Pill size={35} bg={C.sun}>made by an architect</Pill>
          </Pop>
          <Pop at={T.f(14)} out={HOW - 7} x={486} y={SHELF.y + 188} rot={1.5} float={3} seed={3}>
            <Pill size={35} bg={C.cream}>for architecture students</Pill>
          </Pop>
        </>
      )}

      {/* 3. drawings in, board out */}
      <Headline at={HOW} out={howOut} y={TOP} size={84} hiAt={GET} lines={[['Messy sheets in.'], [{hi: 'Jury board out.'}]]} />
      {SHEETS.map((_, n) => (
        <Sheet key={n} n={n} at={HOW + 2 + n * 3} fly={fly0 + n * 3} ty={dropY + 73} />
      ))}
      {frame >= GET && frame < howOut + 10 && (
        <div style={{position: 'absolute', left: BX, top: BY, width: BW, height: BH, zIndex: 20, translate: `${-140 * boardOut}px ${(1 - board) * 160 + Math.sin(frame / 26) * 3}px`, rotate: `${-3 - (1 - board) * 10 - 6 * boardOut}deg`, scale: String((0.1 + 0.9 * board) * (1 - 0.3 * boardOut)), opacity: 1 - boardOut}}>
          <div style={{width: '100%', height: '100%', boxSizing: 'border-box', background: C.white, border: `5px solid ${C.ink}`, borderRadius: 16, boxShadow: `10px 10px 0 ${C.ink}`, overflow: 'hidden'}}>
            <Img src={staticFile('img/board.png')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top'}} />
          </div>
        </div>
      )}
      <Pop at={T.f(127)} out={howOut} x={392} y={SHELF.y + 4} rot={1.5} float={2} seed={5} z={22}>
        <Pill mono size={32}>A1 board · jury-ready</Pill>
      </Pop>
      <Pop at={T.f(129)} out={howOut} x={392} y={SHELF.y + 104} rot={-1.5} float={3} seed={6} z={22}>
        <Pill size={40} bg={C.sun}>+ 10–15 slide jury deck</Pill>
      </Pop>
      <Pop at={T.f(130)} out={howOut} x={392} y={SHELF.y + 210} rot={1.5} float={3} seed={7} z={22}>
        <Pill size={40} bg={C.cream}>in about 5–7 min</Pill>
      </Pop>

      {/* 4. you keep designing */}
      {!short && <Headline at={FOCUS} out={PROOF - 5} y={TOP} size={84} hiAt={T.f(76)} lines={[['Layout: done.'], [{hi: 'You just design.'}]]} />}
      {!short && <TodoCard at={FOCUS + 5} out={PROOF - 5} done />}

      {/* 5. proof */}
      {!short && <Headline at={PROOF} out={END - 5} y={TOP} size={84} hiAt={PROOF + 8} lines={[['Already making'], [{hi: 'real boards.'}]]} />}
      {!short &&
        SAMPLE.map((s, n) => (
          <Pop key={n} at={PROOF + 6 + n * 4} out={END - 5} x={SHELF.x + n * 306} y={SHELF.y + 14} w={288} h={204} rot={s.r} seed={10 + n} float={3}>
            <div style={{width: '100%', height: '100%', boxSizing: 'border-box', background: C.white, border: `5px solid ${C.ink}`, borderRadius: 18, boxShadow: `8px 8px 0 ${C.ink}`, overflow: 'hidden'}}>
              <Img src={staticFile(s.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
            </div>
          </Pop>
        ))}
      {!short && (
        <Pop at={PROOF + 20} out={END - 5} x={SHELF.x} y={SHELF.y + 246} w={SHELF.w} float={0} dy={30} style={{display: 'flex', justifyContent: 'center'}}>
          <Pill size={27} bg={C.cream}>Sample: a student's project, shared with permission</Pill>
        </Pop>
      )}

      <Sfx name="pop" at={[T.f(100) + 2, short ? -1 : BUILT + 4, HOW + 2, short ? -1 : FOCUS, short ? -1 : PROOF + 6, END - 3]} />
      <Sfx name="tick" at={[...lands, ...(short ? [] : [0, 1, 2, 3].map((n) => FOCUS + 14 + n * 6))]} v={0.12} />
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
