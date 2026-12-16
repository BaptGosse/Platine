<script lang="ts">
	import { page } from '$app/state';
	import { COPY } from '#lib/copy/index.ts';
	import { pagePath } from '#lib/config.ts';
	import { langOf } from '#lib/languages.ts';

	const lang = $derived(langOf(page.url.pathname.split('/')[1]));
	const text = $derived(COPY[lang].missing);
</script>

<svelte:head>
	<title>{text.title} | Platine</title>
	<meta name="robots" content="noindex" />
</svelte:head>

<div class="page">
	<section class="column">
		<h1>{text.title}</h1>
		<p class="lead">{text.body}</p>
		<p><a class="button" href={pagePath('', lang)}>{text.link}</a></p>
	</section>
</div>

<style>
	section {
		display: grid;
		gap: 26px;
		align-content: center;
		min-height: 60vh;
	}
</style>
