import {loadFont as loadBricolage} from '@remotion/google-fonts/BricolageGrotesque';
import {loadFont as loadDMSans} from '@remotion/google-fonts/DMSans';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

// Archi Studio's "Highlighter" look: cream paper, ink outlines, hard shadows, lime, coral and sun.
export const C = {ink: '#1B1A17', cream: '#FFF6EA', lime: '#CFF25A', coral: '#FF5A36', sun: '#FFD84D', white: '#FFFFFF'};

export const DISPLAY = loadBricolage('normal', {weights: ['700', '800'], subsets: ['latin']}).fontFamily;
export const BODY = loadDMSans('normal', {weights: ['500', '700'], subsets: ['latin']}).fontFamily;
export const MONO = loadMono('normal', {weights: ['700'], subsets: ['latin']}).fontFamily;

export const FPS = 30;
export const W = 1080;
export const H = 1920;
