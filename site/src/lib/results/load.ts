import { existsSync, readFileSync } from 'node:fs';
import { readJunit, readLcov } from './parse.ts';
import type { PastRun, Results, Run } from './types.ts';

const read = (path: string) => (existsSync(`data/${path}`) ? readFileSync(`data/${path}`, 'utf8') : '');
const readJson = <T>(path: string): T | null => {
	const text = read(path);
	return text ? (JSON.parse(text) as T) : null;
};

/** The reports of the last run, read in `data/` at build time. Any of them can be missing. */
export function loadResults(): Results {
	return {
		files: [...readJunit(read('python/junit.xml'), 'python'), ...readJunit(read('js/junit.xml'), 'js')],
		coverage: [...readLcov(read('python/lcov.info')), ...readLcov(read('js/lcov.info'))],
		run: readJson<Run>('run.json'),
		history: readJson<PastRun[]>('history.json') ?? []
	};
}
