/** Every language of the site. English lives at the root, the others in a folder named after their code. */
export const LANGUAGES = {
	en: { name: 'English', tag: 'en', locale: 'en_GB' },
	fr: { name: 'Français', tag: 'fr', locale: 'fr_FR' },
	de: { name: 'Deutsch', tag: 'de', locale: 'de_DE' },
	nl: { name: 'Nederlands', tag: 'nl', locale: 'nl_NL' },
	it: { name: 'Italiano', tag: 'it', locale: 'it_IT' },
	es: { name: 'Español', tag: 'es', locale: 'es_ES' },
	da: { name: 'Dansk', tag: 'da', locale: 'da_DK' },
	ru: { name: 'Русский', tag: 'ru', locale: 'ru_RU' },
	zh: { name: '简体中文', tag: 'zh-Hans', locale: 'zh_CN' }
} as const;

export type Lang = keyof typeof LANGUAGES;
export const CODES = Object.keys(LANGUAGES) as Lang[];

export const isLang = (code: string | undefined): code is Lang => code !== undefined && Object.hasOwn(LANGUAGES, code);
/** Language of an address of the site, or of the `lang` parameter of its route. */
export const langOf = (code: string | undefined): Lang => (isLang(code) ? code : 'en');
