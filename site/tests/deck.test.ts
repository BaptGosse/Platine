import { expect, test } from 'bun:test';
import { ARM, arc, armAngle, EDGE, LABEL, PIVOT, progressAt, radiusAt } from '../src/lib/deck.ts';

const needle = (angle: number) => {
	const radians = (angle * Math.PI) / 180;
	return Math.hypot(PIVOT.x + ARM * Math.sin(radians), PIVOT.y - ARM * Math.cos(radians));
};

test('the needle lands where the arm is asked to go', () => {
	for (const radius of [EDGE, 70, 50, LABEL]) expect(needle(armAngle(radius))).toBeCloseTo(radius, 6);
});

test('reading the page takes the needle from the edge to the label', () => {
	expect(radiusAt(0)).toBe(EDGE);
	expect(radiusAt(1)).toBe(LABEL);
	expect(radiusAt(2)).toBe(LABEL);
	expect(progressAt(radiusAt(0.3))).toBeCloseTo(0.3, 6);
});

test('an arc starts and ends on its circle', () => {
	expect(arc(10, 0, 90)).toBe('M0.000 -10.000A10.000 10.000 0 0 1 10.000 -0.000');
});
