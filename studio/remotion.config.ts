// Read by every `npx remotion ...` command run from this folder.
import { Config } from '@remotion/cli/config';

// three.js needs a GL backend in the headless browser. ANGLE uses the machine's GPU.
Config.setChromiumOpenGlRenderer('angle');
