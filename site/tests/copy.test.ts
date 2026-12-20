import { expect, test } from 'bun:test';
import { pagePath } from '../src/lib/config.ts';
import { fill, plural } from '../src/lib/copy/text.ts';
import { CODES, LANGUAGES, langOf } from '../src/lib/languages.ts';

const read = async (code: string) => (await Bun.file(`src/lib/copy/${code}.json`).json()) as Record<string, unknown>;
const app = (await Bun.file('../platine/static/locales/en.json').json()) as { legal: Record<string, unknown> };

const PLURAL = /\.(zero|one|two|few|many|other)$/;
const flatten = (value: unknown, path = ''): [string, string][] =>
	typeof value === 'object' && value !== null
		? Object.entries(value).flatMap(([key, inner]) => flatten(inner, path ? `${path}.${key}` : key))
		: [[path, String(value)]];
const placeholders = (text: string) => [...text.matchAll(/\{+(\w+)\}+/g)].map((match) => match[0]).sort();

const english = new Map(flatten(await read('en')));
for (const [key, text] of flatten(app.legal)) if (key !== 'back') english.set(`legal.notice.${key}`, text);
const base = (key: string) => key.replace(PLURAL, '');

for (const code of CODES.filter((c) => c !== 'en')) {
	const texts = new Map(flatten(await read(code)));

	test(`${code}: same texts as English`, () => {
		const expected = [...english.keys()].filter((key) => code !== 'fr' || !key.startsWith('legal.notice.'));
		expect([...new Set([...texts.keys()].map(base))].sort()).toEqual([...new Set(expected.map(base))].sort());
	});

	test(`${code}: same placeholders as English`, () => {
		for (const [key, text] of texts) {
			const reference = english.get(key) ?? english.get(`${base(key)}.other`) ?? '';
			expect([key, placeholders(text)]).toEqual([key, placeholders(reference)]);
		}
	});

	test(`${code}: every plural form of the language`, () => {
		const { pluralCategories } = new Intl.PluralRules(LANGUAGES[code].tag).resolvedOptions();
		const plurals = new Set([...texts.keys()].filter((key) => PLURAL.test(key) && base(key).endsWith('count')).map(base));
		expect(plurals.size).toBeGreaterThan(0);
		for (const key of plurals) for (const category of pluralCategories) expect([...texts.keys()]).toContain(`${key}.${category}`);
	});
}

test('house style: simple hyphens, and the brand is always Platine', async () => {
	for (const code of CODES) {
		for (const [key, text] of flatten(await read(code))) {
			expect([code, key, /[\u2013\u2014]/.test(text)]).toEqual([code, key, false]);
			const prose = text.replace(/platine (download|cookies)|\/tmp\/platine|^platine$/g, '');
			expect([code, key, /\bplatine\b/.test(prose)]).toEqual([code, key, false]);
		}
	}
});

test('plural forms and placeholders', () => {
	expect(fill('{a} of {b}', { a: 1, b: 2 })).toBe('1 of 2');
	expect(fill('{a} {unknown}', { a: 1 })).toBe('1 {unknown}');
	const russian = { one: '{count} тест', few: '{count} теста', many: '{count} тестов', other: '{count} теста' };
	expect([1, 3, 152, 11].map((n) => plural(russian, n, 'ru'))).toEqual(['1 тест', '3 теста', '152 теста', '11 тестов']);
	expect(plural({ other: '{count}' }, 5, 'zh')).toBe('5');
});

test('addresses', () => {
	expect(pagePath('', 'en')).toBe('/');
	expect(pagePath('install', 'en')).toBe('/install/');
	expect(pagePath('', 'fr')).toBe('/fr/');
	expect(pagePath('tests', 'zh')).toBe('/zh/tests/');
	expect(langOf('fr')).toBe('fr');
	expect(langOf('install')).toBe('en');
	expect(langOf('constructor')).toBe('en');
});
