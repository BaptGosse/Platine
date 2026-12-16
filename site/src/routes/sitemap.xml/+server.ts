import { PAGES, pagePath, SITE_URL } from '#lib/config.ts';
import { CODES, LANGUAGES } from '#lib/languages.ts';

export const prerender = true;

export function GET() {
	const alternates = (name: (typeof PAGES)[number]) =>
		CODES.map((code) => `<xhtml:link rel="alternate" hreflang="${LANGUAGES[code].tag}" href="${SITE_URL}${pagePath(name, code)}"/>`).join('');
	const urls = PAGES.flatMap((name) => CODES.map((code) => `<url><loc>${SITE_URL}${pagePath(name, code)}</loc>${alternates(name)}</url>`));
	return new Response(
		`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">${urls.join('')}</urlset>\n`,
		{ headers: { 'content-type': 'application/xml' } }
	);
}
