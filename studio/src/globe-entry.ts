// Separate entry point for the 3D globe, so it can be reviewed without touching Root.tsx.
//
//   npx remotion still src/globe-entry.ts GlobeTest out/globe-1.png --frame=15
//   npx remotion render src/globe-entry.ts GlobeTest out/globe-test.mp4
import { registerRoot } from 'remotion';
import { GlobeRoot } from './GlobeTest';

registerRoot(GlobeRoot);
