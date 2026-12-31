// Separate entry point for the host character, so it can be reviewed and exported
// without touching the reel compositions in Root.tsx.
//
//   npx remotion still src/host-entry.ts HostSheet out/host-sheet.png
//   npx remotion render src/host-entry.ts HostPose out/host-seq --sequence --image-format=png
import { registerRoot } from 'remotion';
import { HostRoot } from './HostSheet';

registerRoot(HostRoot);
