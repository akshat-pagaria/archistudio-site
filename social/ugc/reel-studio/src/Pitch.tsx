import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, DISPLAY} from './theme';
import {clamp, pop} from './kit';

/** A 2-second closing card for Reels that are not about Archi Studio: words only, all readable within a third of a second. */
export const PITCH_FRAMES = 60;

const Line: React.FC<{at: number; children: React.ReactNode}> = ({at, children}) => {
  const frame = useCurrentFrame();
  const s = at === 0 ? 1 : pop(frame, at, {damping: 16, stiffness: 260});
  return <div style={{opacity: Math.min(1, s * 2), translate: `0 ${(1 - s) * 50}px`, whiteSpace: 'nowrap'}}>{children}</div>;
};

export const Pitch: React.FC = () => {
  const frame = useCurrentFrame();
  const mark = interpolate(frame, [9, 16], [0, 1], clamp);
  const url = pop(frame, 7, {damping: 13, stiffness: 240});
  return (
    <AbsoluteFill style={{background: C.cream, alignItems: 'center', justifyContent: 'center', paddingBottom: 130}}>
      <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 112, lineHeight: 1.12, letterSpacing: '-0.035em', color: C.ink, textAlign: 'center'}}>
        <Line at={0}>You design.</Line>
        <Line at={3}>Our AI lays out</Line>
        <Line at={3}>
          your{' '}
          <span style={{position: 'relative', display: 'inline-block', padding: '0 0.12em', margin: '0 -0.04em'}}>
            <span style={{position: 'absolute', inset: '0.08em 0 -0.03em', background: C.lime, borderRadius: 18, transformOrigin: 'left center', scale: `${mark} 1`}} />
            <span style={{position: 'relative'}}>jury board.</span>
          </span>
        </Line>
      </div>
      <div style={{marginTop: 84, scale: String(url), fontFamily: DISPLAY, fontWeight: 800, fontSize: 74, letterSpacing: '-0.025em', lineHeight: 1, color: C.cream, background: C.ink, borderRadius: 30, padding: '30px 50px 38px'}}>
        archistudioai.com
      </div>
    </AbsoluteFill>
  );
};
