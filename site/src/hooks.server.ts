import type { Handle } from '@sveltejs/kit/hooks';
import { LANGUAGES, langOf } from '#lib/languages.ts';

/** Writes the language of the page in <html lang>. */
export const handle: Handle = ({ event, resolve }) =>
	resolve(event, { transformPageChunk: ({ html }) => html.replace('%lang%', LANGUAGES[langOf(event.url.pathname.split('/')[1])].tag) });
