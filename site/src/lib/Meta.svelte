<script lang="ts">
	import { NAME, pagePath, SITE_URL, type PageName } from './config.ts';
	import { CODES, LANGUAGES, type Lang } from './languages.ts';

	let { title, description, page, lang }: { title: string; description: string; page: PageName; lang: Lang } = $props();

	const full = $derived(`${title} | ${NAME}`);
	const url = (code: Lang) => `${SITE_URL}${pagePath(page, code)}`;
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
	<meta property="og:image" content={`${SITE_URL}/social.jpg`} />
	<meta name="twitter:card" content="summary_large_image" />
</svelte:head>
