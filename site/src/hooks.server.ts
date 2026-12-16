import type { Handle } from '@sveltejs/kit/hooks';
import { LANGUAGES, langOf } from '#lib/languages.ts';

/** Writes the language of the page in <html lang>, and asks early for the fonts it needs. */
export const handle: Handle = ({ event, resolve }) => {
	const lang = langOf(event.url.pathname.split('/')[1]);
	const fonts = lang === 'ru' ? /archivo-latin|cyrillic/ : /archivo-latin/;
	return resolve(event, {
		transformPageChunk: ({ html }) => html.replace('%lang%', LANGUAGES[lang].tag),
		preload: ({ type, path }) => type === 'js' || type === 'css' || (type === 'font' && fonts.test(path))
	});
};
