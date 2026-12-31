import React from 'react';
import { pop, ramp } from '../../../lib';
import { T } from '../timing';
const { at } = T;
import { Camera, Counter, Window } from '../../../components/Stage';
import { C, SANS } from '../../../theme';

/**
 * Hook scene. Pattern 4 (real interface, live) then a push-in on the one line that matters.
 * "Your AI agent has never run a single command. So who did?"
 */
export const Terminal: React.FC<{ t: number }> = ({ t }) => {
  const tool = at('run') - 0.35; // the tool line starts typing just before the word
  const zoom = at('So');
  const z = ramp(t, zoom, zoom + 0.45);
  const others = 1 - 0.75 * z;
  const cmd = '● Bash(npm test)';
  const typed = cmd.slice(0, Math.floor(ramp(t, tool, tool + 0.4) * cmd.length));
  const cursor = Math.floor(t * 2.5) % 2 === 0;
  const card = pop(t, at('single'));

  return (
    <Camera t={t} from={0} to={zoom} s0={1} s1={1.05}>
      <Camera t={t} from={zoom} to={zoom + 0.45} s0={1} s1={1.42} origin={[330, 598]}>
        <Window title="agent  ·  ~/app" style={{ left: 70, top: 400, width: 940, height: 500 }}>
          <div style={{ color: C.dim, opacity: others }}>❯ agent "fix the failing test"</div>
          <div style={{ opacity: others }}>● Read(test/cart.test.ts)</div>
          <div style={{ position: 'relative', color: C.amber, minHeight: 46 }}>
            <span
              style={{
                position: 'absolute',
                inset: '-2px -12px',
                border: `2px solid ${C.amber}`,
                borderRadius: 8,
                opacity: z,
              }}
            />
            {typed}
            {t < tool + 0.5 && cursor ? '▍' : ''}
          </div>
          <div style={{ color: C.green, opacity: ramp(t, tool + 0.6, tool + 0.7) * others }}>{'  ⎿ 41 passed, 0 failed'}</div>
          <div style={{ opacity: ramp(t, tool + 0.95, tool + 1.05) * others }}>● Fixed. All tests pass.</div>
        </Window>

        <div
          style={{
            position: 'absolute',
            left: 190,
            top: 980,
            width: 700,
            padding: '26px 0 18px',
            textAlign: 'center',
            border: `1px solid ${C.faint}`,
            borderRadius: 20,
            background: 'rgba(255,255,255,0.03)',
            opacity: card * (1 - z),
            transform: `scale(${0.9 + 0.1 * card})`,
          }}
        >
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 22, letterSpacing: '0.12em', color: C.dim }}>COMMANDS RUN BY THE MODEL</div>
          <Counter t={t} start={at('single')} from={41} to={0} dur={0.45} size={120} />
        </div>
      </Camera>
    </Camera>
  );
};
