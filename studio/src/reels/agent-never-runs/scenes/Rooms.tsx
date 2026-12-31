import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { fly } from '../../../components/Kit';
import { C, MONO, SANS } from '../../../theme';
import { T } from '../timing';

/**
 * Lines 21-22. The reframe, with the one analogy drawn literally (pattern 10).
 * "So your agent isn't one thing. It's a writer that never leaves the room, and a runner that carries out the notes."
 */
export const Rooms: React.FC<{ t: number; from: number; to: number }> = ({ t, from, to }) => {
  const split = ramp(t, T.inLine(21, "isn't"), T.inLine(21, "isn't") + 0.35);
  const writer = T.inLine(22, 'writer');
  const room = T.inLine(22, 'room');
  const runner = T.inLine(22, 'runner');
  const notes = T.inLine(22, 'notes');
  const gap = 40 * split;

  const roomStyle = (x: number, w: number, on: boolean): React.CSSProperties => ({
    position: 'absolute',
    left: x,
    top: 520,
    width: w,
    height: 560,
    boxSizing: 'border-box',
    padding: 28,
    background: C.panel,
    border: `2px solid ${on ? C.amber : C.faint}`,
    boxShadow: on ? '0 0 60px rgba(245,180,55,0.25)' : '0 30px 80px rgba(0,0,0,0.5)',
  });
  const title: React.CSSProperties = { fontFamily: SANS, fontWeight: 700, fontSize: 50, letterSpacing: '0.08em', color: C.white };
  const sub: React.CSSProperties = { fontFamily: MONO, fontSize: 30, color: C.dim, marginTop: 4 };

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.05}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          width: 1080,
          top: 410,
          textAlign: 'center',
          fontFamily: SANS,
          fontWeight: 700,
          fontSize: 52,
          letterSpacing: '0.1em',
          color: C.white,
          opacity: pop(t, from),
        }}
      >
        YOUR AGENT
      </div>

      {/* left room: the writer. Closed door. */}
      <div style={{ ...roomStyle(110 - gap, 430, t >= writer && t < runner), borderRadius: `24px ${24 * split}px ${24 * split}px 24px`, opacity: pop(t, from) }}>
        <div style={{ ...title, opacity: ramp(t, writer - 0.05, writer + 0.1) }}>WRITER</div>
        <div style={{ ...sub, opacity: ramp(t, writer, writer + 0.15) }}>the model</div>
        {/* a desk of pages */}
        <div style={{ position: 'absolute', left: 40, top: 190, opacity: ramp(t, writer, writer + 0.2) }}>
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              style={{ position: 'absolute', left: i * 30, top: i * 24, width: 280, height: 170, borderRadius: 10, background: '#0F1014', border: `2px solid ${C.faint}`, padding: 16, boxSizing: 'border-box' }}
            >
              {[1, 0.8, 0.9, 0.5].map((w, k) => (
                <div key={k} style={{ height: 8, width: `${w * 100}%`, borderRadius: 4, background: i === 2 ? C.amber : 'rgba(255,255,255,0.2)', marginBottom: 14 }} />
              ))}
            </div>
          ))}
        </div>
        {/* the door that stays shut */}
        <div style={{ position: 'absolute', left: 40, bottom: 0, width: 110, height: 190, borderRadius: '10px 10px 0 0', border: `3px solid ${t >= room ? C.red : C.faint}`, borderBottom: 'none', opacity: ramp(t, room - 0.15, room) }}>
          <div style={{ position: 'absolute', right: 14, top: 96, width: 14, height: 14, borderRadius: 7, background: t >= room ? C.red : C.dim }} />
        </div>
        <div style={{ position: 'absolute', left: 166, bottom: 30, fontFamily: SANS, fontWeight: 600, fontSize: 27, letterSpacing: '0.1em', color: C.red, opacity: pop(t, room) }}>NEVER LEAVES</div>
      </div>

      {/* right room: the runner */}
      <div style={{ ...roomStyle(540 + gap, 430, t >= runner), borderRadius: `${24 * split}px 24px 24px ${24 * split}px`, opacity: pop(t, from) }}>
        <div style={{ ...title, opacity: ramp(t, runner - 0.05, runner + 0.1) }}>RUNNER</div>
        <div style={{ ...sub, opacity: ramp(t, runner, runner + 0.15) }}>the harness</div>
        <div style={{ position: 'absolute', left: 28, right: 28, top: 190, borderRadius: 12, background: '#0F1014', border: `2px solid ${C.faint}`, padding: 18, fontFamily: MONO, fontSize: 31, lineHeight: 1.6, color: C.white, opacity: ramp(t, runner, runner + 0.2) }}>
          <div style={{ color: C.amber }}>$ npm test</div>
          <div style={{ color: C.green }}>✓ 42 passed</div>
          <div style={{ color: C.amber }}>$ git push</div>
          <div style={{ color: C.dim }}>main → origin</div>
        </div>
      </div>

      {/* the slot in the wall, and notes going through it both ways */}
      <div style={{ position: 'absolute', left: 500, top: 770, width: 80, height: 14, borderRadius: 7, background: C.bg, border: `2px solid ${C.faint}`, opacity: split }} />
      {[0, 1, 2].map((i) => {
        const s = notes + i * 0.42;
        const right = i % 2 === 0;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              top: 756,
              left: fly(t, [s, s + 0.4], right ? [360, 650] : [650, 360]),
              width: 70,
              height: 44,
              borderRadius: 8,
              background: right ? C.amber : C.blue,
              opacity: fly(t, [s, s + 0.06, s + 0.34, s + 0.4], [0, 1, 1, 0]),
            }}
          />
        );
      })}
    </Camera>
  );
};
