import { expect, test } from 'bun:test';
import { describe, readJunit, readLcov } from '../src/lib/results/parse.ts';

test('test names read as sentences', () => {
	expect(describe('test_write_tags_keeps_the_cover')).toEqual({ name: 'Write tags keeps the cover', detail: '' });
	expect(describe('test_is_spotify[https://x.test/a[1]-True]')).toEqual({ name: 'Is spotify', detail: 'https://x.test/a[1]-True' });
	expect(describe('convert: errors are kept')).toEqual({ name: 'Convert: errors are kept', detail: '' });
});

test('a pytest report is grouped by file, with its failures', () => {
	const [first, second] = readJunit(
		`<testsuites><testsuite name="pytest">
			<testcase classname="tests.test_web" name="test_ok" time="0.012"/>
			<testcase classname="tests.test_web" name="test_bad" time="0.5"><failure message="assert 1 == 2">trace</failure></testcase>
			<testcase classname="tests.test_cli" name="test_later" time="0"><skipped message="no network"/></testcase>
		</testsuite></testsuites>`,
		'python'
	);
	expect(first?.path).toBe('tests/test_web.py');
	expect(first?.tests.map((t) => t.outcome)).toEqual(['passed', 'failed']);
	expect(first?.tests[0]?.ms).toBe(12);
	expect(first?.tests[1]?.message).toBe('assert 1 == 2');
	expect(second?.tests[0]?.outcome).toBe('skipped');
});

test('a Deno report names the file in the suite', () => {
	const [file] = readJunit('<testsuites><testsuite name="./tests/js/lib.test.js"><testcase name="one" time="0.001"/></testsuite></testsuites>', 'js');
	expect(file?.path).toBe('tests/js/lib.test.js');
});

test('a missing report has no test', () => {
	expect(readJunit('', 'python')).toEqual([]);
	expect(readLcov('')).toEqual([]);
});

test('an lcov report gives the coverage of each file', () => {
	expect(readLcov('SF:/home/ci/platine/jobs.py\nFNF:2\nFNH:2\nBRF:4\nBRH:3\nLF:10\nLH:9\nend_of_record\n')).toEqual([
		{ path: 'platine/jobs.py', lines: { hit: 9, total: 10 }, branches: { hit: 3, total: 4 }, functions: { hit: 2, total: 2 } }
	]);
});
