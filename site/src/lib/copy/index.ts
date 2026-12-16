import appEnglish from '$platine/locales/en.json';
import appFrench from '$platine/locales/fr.json';
import { CODES, type Lang } from '#lib/languages.ts';
import type en from './en.json';

type Notice = Omit<typeof appEnglish.legal, 'back'>;
type Widen<T> = T extends string ? string : T extends (infer Item)[] ? Widen<Item>[] : { [Key in keyof T]: Widen<T[Key]> };
export type Copy = Widen<Omit<typeof en, 'legal'>> & { legal: Widen<(typeof en)['legal']> & { notice: Notice } };

const files = import.meta.glob<Copy>('./*.json', { import: 'default', eager: true });

/** English and French use the legal notice of the application itself: it is written in one place. */
const APP: Partial<Record<Lang, Notice>> = { en: appEnglish.legal, fr: appFrench.legal };

export const COPY = Object.fromEntries(
	CODES.map((code) => {
		const copy = files[`./${code}.json`];
		if (!copy) throw new Error(`src/lib/copy/${code}.json is missing`);
		return [code, { ...copy, legal: { ...copy.legal, notice: APP[code] ?? copy.legal.notice } }];
	})
) as Record<Lang, Copy>;

export type { Lang };
