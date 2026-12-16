import { LANGUAGES, type Lang } from '../languages.ts';

/** One text for each plural category of a language, as Intl.PluralRules names them. */
export type Plural = Partial<Record<Intl.LDMLPluralRule, string>> & { other: string };

/** Replaces each `{name}` by its value. */
export const fill = (text: string, values: Record<string, string | number>) =>
	text.replace(/\{(\w+)\}/g, (whole, name: string) => String(values[name] ?? whole));

export const plural = (texts: Plural, count: number, lang: Lang) =>
	fill(texts[new Intl.PluralRules(LANGUAGES[lang].tag).select(count)] ?? texts.other, { count });
