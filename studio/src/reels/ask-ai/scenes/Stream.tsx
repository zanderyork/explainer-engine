import React from 'react';
import { Shot } from '../parts';
import type { SceneProps } from '../parts';

// Line 19. "That's why the answer types out piece by piece. It's being made while you watch."
// The picture is the Blender shot `stream` (blender/ask-ai/stream.py): the phone, close, the question at the top of
// the chat and the answer arriving under it one token piece at a time from "types", each piece flashing orange as
// it lands and leaving a faint tile so the joins show (Sun|light, sc|atters). On "made" the camera pushes in.
// The shot carries everything; no overlay.

export const Stream: React.FC<SceneProps> = ({ from }) => <Shot file="stream" from={from} />;
