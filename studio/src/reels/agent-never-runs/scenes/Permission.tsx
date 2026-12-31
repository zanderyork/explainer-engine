import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera, Window } from '../../../components/Stage';
import { Stamp, fly } from '../../../components/Kit';
import { C, MONO, SANS } from '../../../theme';
import { T } from '../timing';

/**
 * Lines 16-17. First "that's also why": the permission prompt, rebuilt as a real dialog.
 * "That's also why it asks for permission. The harness holds the keys, so the harness decides what actually runs."
 */
export const Permission: React.FC<{ t: number; from: number; to: number }> = ({ t, from, to }) => {
  const asks = T.inLine(16, 'asks');
  const keys = T.inLine(17, 'keys');
  const decides = T.inLine(17, 'decides');
  const actually = T.inLine(17, 'actually');
  const rows = [
    { cmd: 'npm test', at: from + 0.1, verdict: 'ALLOWED', color: C.green, when: decides },
    { cmd: 'rm -rf ./build ./src', at: asks, verdict: 'DENIED', color: C.red, when: actually },
  ];
  const dialog = pop(t, T.inLine(16, 'permission'));

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.05}>
      <Window title="harness  ·  your machine" style={{ left: 80, top: 390, width: 920, height: 660, opacity: pop(t, from) }}>
        <div style={{ color: C.dim, marginBottom: 14 }}>requests from the model</div>
        {rows.map((r, i) => {
          const p = pop(t, r.at);
          const done = ramp(t, r.when, r.when + 0.1);
          return (
            <div
              key={r.cmd}
              style={{
                position: 'relative',
                marginBottom: 18,
                padding: '16px 20px',
                borderRadius: 14,
                border: `2px solid ${done > 0.5 ? r.color : C.amber}`,
                background: '#0F1014',
                opacity: p,
                transform: `translateY(${(1 - p) * -40}px)`,
              }}
            >
              <span style={{ color: C.dim }}>Bash(</span>
              <span style={{ color: C.white }}>{r.cmd}</span>
              <span style={{ color: C.dim }}>)</span>
              <Stamp x={i === 0 ? 560 : 580} y={0} label={r.verdict} color={r.color} p={pop(t, r.when)} rotate={i === 0 ? -6 : 7} />
            </div>
          );
        })}

        {/* the dialog only the person at the keyboard can answer */}
        <div
          style={{
            marginTop: 10,
            padding: '22px 26px',
            borderRadius: 18,
            background: '#1D1F26',
            border: `2px solid ${C.faint}`,
            fontFamily: SANS,
            opacity: dialog,
            transform: `scale(${0.9 + 0.1 * dialog})`,
          }}
        >
          <div style={{ fontSize: 36, fontWeight: 600, color: C.white }}>Allow this command?</div>
          <div style={{ fontFamily: MONO, fontSize: 28, color: C.dim, margin: '6px 0 18px' }}>rm -rf ./build ./src</div>
          <div style={{ display: 'flex', gap: 16 }}>
            {[
              { label: 'Deny', hot: t >= actually, color: C.red },
              { label: 'Allow once', hot: false, color: C.green },
            ].map((b) => (
              <span
                key={b.label}
                style={{
                  flex: 1,
                  textAlign: 'center',
                  padding: '14px 0',
                  borderRadius: 12,
                  fontSize: 32,
                  fontWeight: 600,
                  color: b.hot ? C.bg : C.white,
                  background: b.hot ? b.color : 'rgba(255,255,255,0.08)',
                }}
              >
                {b.label}
              </span>
            ))}
          </div>
        </div>
      </Window>

      {/* the key stays with the harness */}
      <svg
        viewBox="0 0 120 60"
        style={{
          position: 'absolute',
          left: 830,
          top: fly(t, [keys, keys + 0.25], [290, 362]),
          width: 130,
          opacity: pop(t, keys),
          transform: `rotate(${fly(t, [keys, keys + 0.3], [-40, -12])}deg)`,
        }}
      >
        <circle cx={26} cy={30} r={20} fill="none" stroke={C.amber} strokeWidth={9} />
        <path d="M46 30 H112 M92 30 V46 M106 30 V42" fill="none" stroke={C.amber} strokeWidth={9} strokeLinecap="round" />
      </svg>
    </Camera>
  );
};
