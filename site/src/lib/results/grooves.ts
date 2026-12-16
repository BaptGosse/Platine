import { EDGE, LABEL } from '../deck.ts';
import type { Test, TestFile } from './types.ts';

export interface Groove {
	file: TestFile;
	test: Test;
	id: string;
	radius: number;
	from: number;
	to: number;
}

const GAP = 1.5;
/** Wider gap between the two sides. */
const TURN = 2.2;
/** Space left between two grooves of the same track, along the groove. */
const BREATH = 1.5;

export const testId = (file: TestFile, index: number) => `${file.path.replace(/^tests\//, '').replace(/[^\w]+/g, '-')}-${index + 1}`;

/** Every file of tests is a track, wider when it has more tests, and every test an arc of it. */
export function press(files: TestFile[]): { grooves: Groove[]; width: number } {
	if (!files.length) return { grooves: [], width: 0 };
	const rows = files.map((file) => Math.max(1, Math.round(file.tests.length / 9)));
	const turns = files.filter((file, i) => i > 0 && file.side !== files[i - 1]?.side).length;
	const room = EDGE - LABEL - 5 - GAP * (files.length - 1) - TURN * turns;
	const width = room / rows.reduce((a, b) => a + b, 0);
	const grooves: Groove[] = [];
	let radius = EDGE - 1;
	files.forEach((file, i) => {
		if (i > 0) radius -= GAP + (file.side === files[i - 1]?.side ? 0 : TURN);
		const count = rows[i] ?? 1;
		for (let row = 0; row < count; row++) {
			const start = Math.round((row * file.tests.length) / count);
			const end = Math.round(((row + 1) * file.tests.length) / count);
			const middle = radius - width / 2;
			const step = 360 / Math.max(1, end - start);
			const rest = end - start > 1 ? (BREATH / middle) * (180 / Math.PI) : 1;
			for (let index = start; index < end; index++) {
				const test = file.tests[index];
				const from = (index - start) * step + rest / 2;
				if (test) grooves.push({ file, test, id: testId(file, index), radius: middle, from, to: from + step - rest });
			}
			radius -= width;
		}
	});
	return { grooves, width };
}
