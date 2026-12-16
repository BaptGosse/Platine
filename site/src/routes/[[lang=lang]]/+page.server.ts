import { loadResults } from '#lib/results/load.ts';

export const load = () => ({ tests: loadResults().files.reduce((sum, file) => sum + file.tests.length, 0) });
