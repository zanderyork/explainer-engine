import React from 'react';
import { pop, ramp, typed } from '../../../lib';
import { Camera, Counter, Window } from '../../../components/Stage';
import { C, SANS } from '../../../theme';
import { T } from '../timing';

/**
 * Lines 1-4. Pattern 4 (real interface, live), then a push-in.
 * "Your AI agent has never run a single command. Not one. And it still fixed your bug,
 *  ran your tests, and pushed the code. So who did all that?"
 */
export const Hook: React.FC<{ t: number }> = ({ t }) => {
  const single = T.inLine(1, 'single');
  const one = T.inLine(2, 'one');
  const who = T.line(4);
  const z = ramp(t, who, who + 0.45);

  const rows: { text: string; tail?: string; show: number; hot?: number; dim?: boolean }[] = [
    { text: '❯ agent "fix the checkout bug"', show: -1, dim: true },
    { text: '● Read(src/cart.ts)', show: -1 },
    { text: '● Edit(src/cart.ts)', tail: '+2 −1', show: 0.1, hot: T.inLine(3, 'bug') },
    { text: '● Bash(npm test)', tail: '✓ 41 passed', show: 0.6, hot: T.inLine(3, 'tests') },
    { text: '● Bash(git push)', tail: 'main → origin', show: 1.1, hot: T.inLine(3, 'code') },
    { text: '● Done. Checkout works again.', show: 1.6 },
  ];
  const card = pop(t, T.inLine(1, 'run'));
  const pulse = pop(t, one);

  return (
    <Camera t={t} from={0} to={who} s0={1} s1={1.06}>
      <Camera t={t} from={who} to={who + 0.45} s0={1} s1={1.1} origin={[540, 660]}>
        <Window title="agent  ·  ~/shop" style={{ left: 60, top: 370, width: 960, height: 500 }}>
          {rows.map((r) => {
            const lit = r.hot !== undefined ? ramp(t, r.hot, r.hot + 0.12) : 0;
            const fade = r.hot !== undefined ? 1 : 1 - 0.7 * z;
            return (
              <div key={r.text} style={{ position: 'relative', minHeight: 53, opacity: (r.show < 0 ? 1 : ramp(t, r.show, r.show + 0.05)) * fade }}>
                <span
                  style={{
                    position: 'absolute',
                    inset: '0 -14px',
                    borderRadius: 8,
                    background: 'rgba(245,180,55,0.13)',
                    border: `2px solid ${C.amber}`,
                    opacity: lit,
                  }}
                />
                <span style={{ position: 'relative', color: r.dim ? C.dim : lit > 0.5 ? C.amber : C.white }}>
                  {r.show < 0 ? r.text : typed(r.text, t, r.show, 70)}
                </span>
                {r.tail ? (
                  <span style={{ position: 'relative', float: 'right', color: C.green, opacity: ramp(t, r.show + 0.35, r.show + 0.45) }}>{r.tail}</span>
                ) : null}
              </div>
            );
          })}
        </Window>

        <div
          style={{
            position: 'absolute',
            left: 150,
            top: 930,
            width: 780,
            padding: '34px 0 18px',
            textAlign: 'center',
            border: `2px solid ${t >= one ? C.blue : C.faint}`,
            borderRadius: 20,
            background: 'rgba(255,255,255,0.03)',
            opacity: card * (1 - z),
            transform: `scale(${(0.9 + 0.1 * card) * (t >= one ? 1.08 - 0.08 * pulse : 1)})`,
          }}
        >
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: '0.12em', color: C.dim }}>COMMANDS RUN BY THE MODEL</div>
          <Counter t={t} start={single - 0.15} from={3} to={0} dur={0.4} size={190} />
        </div>

        <div
          style={{
            position: 'absolute',
            left: 790,
            top: 880,
            fontFamily: SANS,
            fontWeight: 700,
            fontSize: 150,
            color: C.amber,
            opacity: pop(t, T.inLine(4, 'who')),
            transform: `scale(${pop(t, T.inLine(4, 'who'))}) rotate(8deg)`,
          }}
        >
          ?
        </div>
      </Camera>
    </Camera>
  );
};
