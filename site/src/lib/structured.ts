import { IMAGE, NAME, pagePath, PUBLISHER, REPOSITORY_URL, SITE_URL, type PageName } from './config.ts';
import { CODES, LANGUAGES, type Lang } from './languages.ts';

/** What search engines read about a page, in the vocabulary of schema.org. */
export function structuredData(page: PageName, lang: Lang, title: string, description: string) {
	const url = `${SITE_URL}${pagePath(page, lang)}`;
	const person = { '@type': 'Person', '@id': `${SITE_URL}/#author`, name: PUBLISHER, url: 'https://github.com/BaptGosse' };
	const site = { '@type': 'WebSite', '@id': `${SITE_URL}/#site`, name: NAME, url: `${SITE_URL}/`, publisher: { '@id': person['@id'] }, inLanguage: CODES.map((code) => LANGUAGES[code].tag) };
	const current = { '@type': 'WebPage', '@id': url, url, name: title, description, inLanguage: LANGUAGES[lang].tag, isPartOf: { '@id': site['@id'] } };
	const graph: object[] = [person, site, current];
	if (page) {
		graph.push({
			'@type': 'BreadcrumbList',
			itemListElement: [
				{ '@type': 'ListItem', position: 1, name: NAME, item: `${SITE_URL}${pagePath('', lang)}` },
				{ '@type': 'ListItem', position: 2, name: title }
			]
		});
	} else {
		graph.push({
			'@type': ['SoftwareApplication', 'WebApplication'],
			'@id': `${SITE_URL}/#app`,
			name: NAME,
			description,
			url,
			applicationCategory: 'MultimediaApplication',
			operatingSystem: 'Linux, Windows, macOS, Android, iOS',
			softwareRequirements: 'Docker, Podman, Kubernetes or Python 3.12',
			isAccessibleForFree: true,
			offers: { '@type': 'Offer', price: 0, priceCurrency: 'EUR' },
			license: `${REPOSITORY_URL}/blob/main/LICENSE`,
			downloadUrl: `${REPOSITORY_URL}/releases/latest`,
			installUrl: `${SITE_URL}${pagePath('install', lang)}`,
			image: `${SITE_URL}/social.jpg`,
			sameAs: [REPOSITORY_URL, `https://${IMAGE}`],
			author: { '@id': person['@id'] }
		});
	}
	return { '@context': 'https://schema.org', '@graph': graph };
}
