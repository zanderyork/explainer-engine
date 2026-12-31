import { loadFont as loadPoppins } from '@remotion/google-fonts/Poppins';
import { loadFont as loadMono } from '@remotion/google-fonts/JetBrainsMono';

export const W = 1080;
export const H = 1920;
export const FPS = 30;

export const SANS = loadPoppins('normal', { weights: ['400', '600', '700'], subsets: ['latin'] }).fontFamily;
export const MONO = loadMono('normal', { weights: ['400', '700'], subsets: ['latin'] }).fontFamily;

export const C = {
  bg: '#0B0B0E',
  panel: '#15161A',
  white: '#FFFFFF',
  dim: 'rgba(255,255,255,0.45)',
  faint: 'rgba(255,255,255,0.12)',
  amber: '#F5B437', // the one energy colour: whatever is active or flowing
  blue: '#4C8DFF', // second signal, and the caption box
  red: '#FF5A4F', // failure only
  green: '#3DDC84', // success only
};

// Layout zones, in pixels from the top. See references/style-bible.md.
export const Z = {
  captionTop: 170,
  stageTop: 330,
  stageBottom: 1300,
  footY: 1318,
  hostTop: 1290,
  hostSize: 640,
  safeBottom: 1750,
  safeRight: 950,
};
