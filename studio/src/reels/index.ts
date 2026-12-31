import type { ReelDef } from './types';
import { sample } from './sample';
import { agentNeverRuns } from './agent-never-runs';
import { textMessage } from './text-message';
import { tapToPay } from './tap-to-pay';
import { fdeArchetype } from './fde-archetype';
import { askAi } from './ask-ai';

// Register every reel here. The id is the composition name used by `npm run render -- <id>`.
export const reels: ReelDef[] = [askAi, fdeArchetype, tapToPay, textMessage, agentNeverRuns, sample];
