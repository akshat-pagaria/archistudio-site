import React from 'react';
import {Composition} from 'remotion';
import {BoardReel} from './Board';
import {PortfolioReel} from './Portfolio';
import {Pitch, PITCH_FRAMES} from './Pitch';
import {ReelData} from './kit';
import board from './data/board.json';
import boardShort from './data/board-short.json';
import portfolio from './data/portfolio.json';

const TAIL = 96; // the end card holds for 3.2 s

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="FounderBoard" component={BoardReel} durationInFrames={board.frames + TAIL} fps={30} width={1080} height={1920} defaultProps={{data: board as ReelData, dir: 'board'}} />
      <Composition id="FounderBoardShort" component={BoardReel} durationInFrames={boardShort.frames + TAIL} fps={30} width={1080} height={1920} defaultProps={{data: boardShort as ReelData, dir: 'board-short', short: true}} />
      <Composition id="FounderPortfolio" component={PortfolioReel} durationInFrames={portfolio.frames + 26 + TAIL} fps={30} width={1080} height={1920} defaultProps={{data: portfolio as ReelData, dir: 'portfolio'}} />
      <Composition id="Pitch" component={Pitch} durationInFrames={PITCH_FRAMES} fps={30} width={1080} height={1920} />
    </>
  );
};
