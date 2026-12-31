import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera, Window } from '../../../components/Stage';
import { C, MONO, SANS } from '../../../theme';
import { T } from '../timing';

const PEOPLE = [
  { name: 'Sam', tint: '#7C8CF8' },
  { name: 'Priya', tint: '#F28FB1' },
  { name: 'Marcus', tint: '#5EC8B5' },
  { name: 'Dev team', tint: '#F5B437' },
];

/**
 * Line 23. Pattern 14: the ask drawn as an app's own share sheet, and a return to the opening shot.
 * "Send this to someone who thinks the AI is typing in their terminal."
 */
export const Share: React.FC<{ t: number; from: number; to: number }> = ({ t, from, to }) => {
  const someone = T.inLine(23, 'someone');
  const typing = T.inLine(23, 'typing');
  const terminal = T.inLine(23, 'terminal');
  const sheet = pop(t, from + 0.1);
  const pressed = pop(t, terminal + 0.25);

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.04}>
      {/* callback to the hook: the same terminal, now with the truth labelled */}
      <Window title="agent  ·  ~/shop" style={{ left: 70, top: 360, width: 940, height: 290, opacity: pop(t, from) }}>
        <div style={{ color: C.amber }}>
          ● Bash(npm test)
          <span style={{ color: C.dim, opacity: ramp(t, typing, typing + 0.15) }}>{'   ← a note, not a keystroke'}</span>
        </div>
        <div style={{ color: C.green }}>{'  ⎿ ✓ 42 passed'}</div>
        <div style={{ color: C.dim, opacity: ramp(t, terminal, terminal + 0.15) }}>{'  run by: the harness'}</div>
      </Window>

      {/* share sheet */}
      <div
        style={{
          position: 'absolute',
          left: 60,
          top: 680 + (1 - sheet) * 700,
          width: 960,
          height: 640,
          boxSizing: 'border-box',
          padding: '18px 40px',
          borderRadius: '36px 36px 0 0',
          background: '#1D1F26',
          border: `1px solid ${C.faint}`,
          fontFamily: SANS,
        }}
      >
        <div style={{ width: 70, height: 8, borderRadius: 4, background: 'rgba(255,255,255,0.25)', margin: '0 auto 22px' }} />
        <div style={{ height: 70, borderRadius: 18, background: 'rgba(255,255,255,0.07)', display: 'flex', alignItems: 'center', padding: '0 24px', fontSize: 28, color: C.dim }}>Search</div>
        <div style={{ display: 'flex', justifyContent: 'space-between', margin: '34px 10px 30px' }}>
          {PEOPLE.map((p, i) => {
            const picked = i === 0 ? pop(t, someone) : i === 3 ? pop(t, typing) : 0;
            return (
              <div key={p.name} style={{ width: 180, textAlign: 'center', opacity: pop(t, from + 0.2 + i * 0.06) }}>
                <div style={{ position: 'relative', width: 130, height: 130, margin: '0 auto', borderRadius: 65, background: p.tint, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 54, fontWeight: 700, color: C.bg }}>
                  {p.name[0]}
                  <span
                    style={{
                      position: 'absolute',
                      right: -4,
                      bottom: -4,
                      width: 46,
                      height: 46,
                      borderRadius: 23,
                      background: C.blue,
                      border: '4px solid #1D1F26',
                      color: C.white,
                      fontSize: 26,
                      lineHeight: '46px',
                      transform: `scale(${picked})`,
                    }}
                  >
                    ✓
                  </span>
                </div>
                <div style={{ marginTop: 12, fontSize: 30, color: C.white }}>{p.name}</div>
              </div>
            );
          })}
        </div>
        <div style={{ fontFamily: MONO, fontSize: 28, color: C.dim, marginBottom: 16, opacity: ramp(t, someone, someone + 0.2) }}>“the AI is NOT typing in your terminal”</div>
        <div
          style={{
            height: 92,
            borderRadius: 22,
            background: t >= someone ? C.blue : 'rgba(255,255,255,0.1)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: 34,
            fontWeight: 700,
            color: C.white,
            transform: `scale(${t >= terminal + 0.25 ? 0.94 + 0.06 * pressed : 1})`,
          }}
        >
          {t >= terminal + 0.45 ? 'Sent ✓' : 'Send'}
        </div>
      </div>
    </Camera>
  );
};
