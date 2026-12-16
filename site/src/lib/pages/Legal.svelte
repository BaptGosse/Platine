<script lang="ts">
	import Meta from '#lib/Meta.svelte';
	import { HOST, PUBLISHER, REPOSITORY_URL } from '#lib/config.ts';
	import { COPY } from '#lib/copy/index.ts';
	import { fill as fillText } from '#lib/copy/text.ts';
	import type { Lang } from '#lib/languages.ts';

	let { lang }: { lang: Lang } = $props();

	const legal = $derived(COPY[lang].legal);
	const text = $derived(legal.notice);
	const sections = $derived(Object.values(text).filter((part) => typeof part === 'object'));
	const fill = (body: string) => body.replaceAll('{{ttl}}', legal.ttl);
</script>

<Meta title={text.title} description={text.intro} page="legal" {lang} />

<div class="page">
	<article class="column">
		<h1>{text.title}</h1>
		<p class="lead">{text.intro}</p>
		{#each sections as section (section.title)}
			<section>
				<h2>{section.title}</h2>
				<p>{fill(section.body)}</p>
			</section>
		{/each}
		<section>
			<h2>{legal.site.title}</h2>
			<p>{fillText(legal.site.body, { publisher: PUBLISHER, host: HOST })}</p>
			<p><a href={`${REPOSITORY_URL}/issues`}>{REPOSITORY_URL.replace('https://', '')}/issues</a></p>
		</section>
		<p class="soft">{text.note}</p>
	</article>
</div>

<style>
	article {
		display: grid;
		gap: 36px;
		padding-block: clamp(56px, 13vh, 120px) 72px;
	}

	h1 {
		font-size: clamp(2.25rem, 4vw + 0.75rem, 4rem);
	}

	section {
		display: grid;
		gap: 8px;
	}

	h2 {
		font-size: 1.375rem;
		letter-spacing: -0.01em;
	}
</style>
