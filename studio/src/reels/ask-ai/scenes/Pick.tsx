import React from 'react';
import { Shot } from '../parts';
import type { SceneProps } from '../parts';

// Line 18. "It picks one. Sends it to your screen. Then runs the whole thing again."
// The picture is the Blender shot `pick` (blender/ask-ai/pick.py): on "one" the Sun key and its bar light orange and
// the key lifts out; on "screen" it flies up and out past the lens; on "again" every bar sinks and rises in a new
// pattern, and `light` is now the tallest. No overlays: the keys carry their own words.

export const Pick: React.FC<SceneProps> = ({ from }) => <Shot file="pick" from={from} />;
