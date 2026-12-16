import { expect, test } from 'bun:test';
import { EDGE, LABEL } from '../src/lib/deck.ts';
import { press } from '../src/lib/results/grooves.ts';
import type { TestFile } from '../src/lib/results/types.ts';

const file = (path: string, side: TestFile['side'], count: number): TestFile => ({
	path,
	side,
	tests: Array.from({ length: count }, (_, i) => ({ name: `${i}`, detail: '', ms: 1, outcome: 'passed', message: '' }))
});

test('every test has its groove, between the edge and the label', () => {
	const files = [file('tests/test_a.py', 'python', 30), file('tests/test_b.py', 'python', 1), file('tests/js/c.test.js', 'js', 28)];
	const { grooves, width } = press(files);
	expect(grooves).toHaveLength(59);
	expect(new Set(grooves.map((g) => g.id)).size).toBe(59);
	for (const groove of grooves) {
		expect(groove.radius + width / 2).toBeLessThanOrEqual(EDGE);
		expect(groove.radius - width / 2).toBeGreaterThan(LABEL);
		expect(groove.to).toBeGreaterThan(groove.from);
		expect(groove.to - groove.from).toBeLessThan(360);
	}
});

test('without a report, the record is blank', () => {
	expect(press([]).grooves).toEqual([]);
});
