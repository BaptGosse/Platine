export type Outcome = 'passed' | 'failed' | 'skipped';

export interface Test {
	/** The test function, as a sentence. */
	name: string;
	/** The case of a parametrized test. */
	detail: string;
	ms: number;
	outcome: Outcome;
	message: string;
}

export interface TestFile {
	path: string;
	side: 'python' | 'js';
	tests: Test[];
}

export interface Covered {
	hit: number;
	total: number;
}

export interface CoveredFile {
	path: string;
	lines: Covered;
	branches: Covered;
	functions: Covered;
}

/** What the CI writes about its run in `data/run.json`. */
export interface Run {
	commit: string;
	date: string;
	url: string;
	/** Conclusion of each check: `success`, `failure`, `skipped`... */
	checks: Record<string, string>;
}

export interface PastRun {
	commit: string;
	title: string;
	date: string;
	url: string;
	conclusion: string;
}

export interface Results {
	files: TestFile[];
	coverage: CoveredFile[];
	run: Run | null;
	history: PastRun[];
}
