<script lang="ts">
	import { NAME, pagePath, SITE_URL, type PageName } from './config.ts';
	import { CODES, LANGUAGES, type Lang } from './languages.ts';
	import { structuredData } from './structured.ts';

	let { title, description, page, lang }: { title: string; description: string; page: PageName; lang: Lang } = $props();

	const full = $derived(title.startsWith(NAME) ? title : `${title} | ${NAME}`);
	const url = (code: Lang) => `${SITE_URL}${pagePath(page, code)}`;
	// `<` is escaped so that no text can close the tag.
	const data = $derived(JSON.stringify(structuredData(page, lang, full, description)).replaceAll('<', '\\u003c'));
</script>

<svelte:head>
	<title>{full}</title>
	<meta name="description" content={description} />
	<link rel="canonical" href={url(lang)} />
	{#each CODES as code (code)}<link rel="alternate" hreflang={LANGUAGES[code].tag} href={url(code)} />{/each}
	<link rel="alternate" hreflang="x-default" href={url('en')} />
	<meta property="og:type" content="website" />
	<meta property="og:site_name" content={NAME} />
	<meta property="og:title" content={full} />
	<meta property="og:description" content={description} />
	<meta property="og:url" content={url(lang)} />
	<meta property="og:locale" content={LANGUAGES[lang].locale} />
	{#each CODES.filter((code) => code !== lang) as code (code)}<meta property="og:locale:alternate" content={LANGUAGES[code].locale} />{/each}
	<meta property="og:image" content={`${SITE_URL}/social.jpg`} />
	<meta property="og:image:width" content="1200" />
	<meta property="og:image:height" content="630" />
	<meta property="og:image:alt" content={full} />
	<meta name="twitter:card" content="summary_large_image" />
	<meta name="robots" content="max-image-preview:large" />
	<!-- eslint-disable-next-line svelte/no-at-html-tags -- data of this page, escaped above -->
	{@html `<script type="application/ld+json">${data}</script>`}
</svelte:head>
