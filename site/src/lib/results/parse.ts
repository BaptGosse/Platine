import { XMLParser } from 'fast-xml-parser';
import type { CoveredFile, Outcome, Test, TestFile } from './types.ts';

interface Case {
	name: string;
	classname?: string;
	time?: string;
	failure?: unknown;
	error?: unknown;
	skipped?: unknown;
}

const parser = new XMLParser({
	ignoreAttributes: false,
	attributeNamePrefix: '',
	isArray: (name) => name === 'testsuite' || name === 'testcase'
});

const sentence = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);

/** `test_is_spotify[link-True]` reads "Is spotify", with "link-True" as its detail. */
export function describe(name: string): { name: string; detail: string } {
	const [, base = name, detail = ''] = /^([^[]+)(?:\[(.*)\])?$/s.exec(name) ?? [];
	return /^test_/.test(base)
		? { name: sentence(base.replace(/^test_/, '').replaceAll('_', ' ')), detail }
		: { name: sentence(name), detail: '' };
}

function message(problem: unknown): string {
	if (typeof problem === 'string') return problem;
	if (problem && typeof problem === 'object') {
		const { message: short, '#text': full } = problem as { message?: string; '#text'?: string };
		return short ?? full ?? '';
	}
	return '';
}

function outcome(test: Case): Outcome {
	if (test.failure !== undefined || test.error !== undefined) return 'failed';
	return test.skipped === undefined ? 'passed' : 'skipped';
}

/** Tests of a JUnit report, by file, in the order they ran. pytest and Deno name the file differently. */
export function readJunit(xml: string, side: TestFile['side']): TestFile[] {
	const suites: { name: string; testcase?: Case[] }[] = parser.parse(xml).testsuites?.testsuite ?? [];
	const files = new Map<string, Test[]>();
	for (const suite of suites) {
		for (const test of suite.testcase ?? []) {
			const path =
				side === 'python' ? `${(test.classname ?? suite.name).replaceAll('.', '/')}.py` : suite.name.replace(/^\.\//, '');
			const tests = files.get(path) ?? [];
			tests.push({
				...describe(test.name),
				ms: Number(test.time ?? 0) * 1000,
				outcome: outcome(test),
				message: message(test.failure ?? test.error)
			});
			files.set(path, tests);
		}
	}
	return [...files].map(([path, tests]) => ({ path, side, tests }));
}

/** Coverage of each file of an lcov report. */
export function readLcov(text: string, root: RegExp = /^.*(?=platine\/)/): CoveredFile[] {
	return text
		.split('end_of_record')
		.filter((record) => record.includes('SF:'))
		.map((record) => {
			const value = (key: string) => new RegExp(`^${key}:(.*)$`, 'm').exec(record)?.[1] ?? '';
			const covered = (hit: string, total: string) => ({ hit: Number(value(hit)), total: Number(value(total)) });
			return {
				path: value('SF').replace(root, ''),
				lines: covered('LH', 'LF'),
				branches: covered('BRH', 'BRF'),
				functions: covered('FNH', 'FNF')
			};
		});
}
