<script lang="ts">
	import Command from '#lib/Command.svelte';
	import Meta from '#lib/Meta.svelte';
	import Record from '#lib/Record.svelte';
	import { REPOSITORY_URL } from '#lib/config.ts';
	import { COMMANDS } from '#lib/commands.ts';
	import { COPY } from '#lib/copy/index.ts';
	import { plural } from '#lib/copy/text.ts';
	import type { Lang } from '#lib/languages.ts';
	import { link } from '#lib/link.ts';

	let { lang, tests }: { lang: Lang; tests: number } = $props();

	const text = $derived(COPY[lang].home);
	const words = $derived(COPY[lang].copy);
</script>

<Meta title={text.title} description={text.description} page="" {lang} />

<div class="page">
	<section class="opening column" data-track>
		<h1>{text.heading}</h1>
		<p class="lead">{text.lead}</p>
		<p class="actions">
			<a class="button" href={link('install', lang)}>{text.install}</a>
			<a href={REPOSITORY_URL}>{text.source}</a>
		</p>
		<p class="hint">{text.hint}</p>
	</section>

	<Record>
		{#snippet label()}<b>Platine</b><span>320 kbps</span>{/snippet}
	</Record>

	<section class="app" data-track>
		<div class="column">
			<h2>{text.app.heading}</h2>
			<p class="lead">{text.app.body}</p>
		</div>
		<div class="screens">
			<div class="desktop">
				<enhanced:img class="on-red" src="$platine/brand/screenshot-dark.png" alt={text.app.desktop} sizes="(min-width: 1100px) 940px, 94vw" loading="lazy" />
				<enhanced:img class="on-dark" src="$platine/brand/screenshot-wide.png" alt={text.app.desktop} sizes="(min-width: 1100px) 940px, 94vw" loading="lazy" />
			</div>
			<div class="phone">
				<enhanced:img src="$platine/brand/screenshot-narrow.png" alt={text.app.phone} sizes="240px" loading="lazy" />
			</div>
		</div>
	</section>

	<section class="column" data-track>
		<h2>{text.sources.heading}</h2>
		<ul class="sources">
			{#each text.sources.list as source (source.name)}
				<li>
					<h3>{source.name}</h3>
					<p>{source.body}</p>
				</li>
			{/each}
		</ul>
		<p class="rest">
			{text.sources.rest} <a href="https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md">{text.sources.restLink}</a>.
		</p>
	</section>

	<section class="column" data-track>
		<h2>{text.file.heading}</h2>
		<p class="lead">{text.file.body}</p>
		<figure>
			<figcaption>{text.file.caption}</figcaption>
			<dl>
				{#each text.file.fields as [name, value] (name)}
					<div>
						<dt>{name}</dt>
						<dd>{value}</dd>
					</div>
				{/each}
			</dl>
		</figure>
		<p class="soft">{text.file.honest}</p>
	</section>

	<section class="column" data-track>
		<h2>{text.yours.heading}</h2>
		<dl class="yours">
			{#each text.yours.list as [name, body] (name)}
				<div>
					<dt>{name}</dt>
					<dd>{body}</dd>
				</div>
			{/each}
		</dl>
	</section>

	<section class="column" data-track>
		<h2>{tests ? plural(text.tests.count, tests, lang) : text.tests.none}</h2>
		<p class="lead">{text.tests.body}</p>
		<p><a class="strong" href={link('tests', lang)}>{text.tests.link}</a></p>
	</section>

	<section class="end column" data-track>
		<h2>{text.end.heading}</h2>
		<p class="lead">{text.end.body}</p>
		<Command text={COMMANDS.run} {words} />
		<p><a class="strong" href={link('install', lang)}>{text.end.link}</a></p>
	</section>
</div>

<style>
	section {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: 22px;
		padding-block: clamp(72px, 15vh, 150px);
	}

	.app .column {
		display: grid;
		gap: 22px;
	}

	.opening {
		gap: 28px;
		align-content: center;
		min-height: min(86vh, 860px);
		padding-block: 64px 48px;
	}

	.actions {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 14px 26px;
		font-weight: 620;
	}

	.hint {
		display: none;
		color: var(--ink-soft);
		font-size: 0.9375rem;
	}

	/* The application in its other theme, so that it stands out from the page. */
	.screens {
		position: relative;
		max-width: 1080px;
		margin-top: 18px;
		padding-bottom: 36px;
	}

	.screens :global(img) {
		display: block;
		width: 100%;
		height: auto;
	}

	.desktop {
		overflow: hidden;
		width: calc(100% - 90px);
		border-radius: 16px;
		box-shadow: 0 30px 70px rgb(20 0 2 / 0.45);
	}

	.phone {
		position: absolute;
		right: 0;
		bottom: 0;
		overflow: hidden;
		width: clamp(112px, 24%, 240px);
		border: 6px solid var(--vinyl);
		border-radius: clamp(18px, 3vw, 34px);
		box-shadow: 0 24px 60px rgb(20 0 2 / 0.5);
	}

	.desktop :global(picture:has(.on-dark)) {
		display: none;
	}

	:global(:root:is([data-theme='dark'], [data-theme='white'])) .desktop :global(picture:has(.on-dark)) {
		display: contents;
	}

	:global(:root:is([data-theme='dark'], [data-theme='white'])) .desktop :global(picture:has(.on-red)) {
		display: none;
	}

	@media (prefers-color-scheme: dark) {
		:global(:root:not([data-theme])) .desktop :global(picture:has(.on-dark)) {
			display: contents;
		}

		:global(:root:not([data-theme])) .desktop :global(picture:has(.on-red)) {
			display: none;
		}
	}

	.sources {
		display: grid;
		gap: 20px;
		margin-top: 10px;
	}

	.sources li {
		display: grid;
		gap: 2px;
	}

	.sources h3 {
		font-size: clamp(1.75rem, 3.6vw, 3rem);
		font-weight: 300;
		font-stretch: 125%;
		line-height: 1.1;
		letter-spacing: -0.03em;
	}

	.sources p {
		max-width: 34rem;
		color: var(--ink-soft);
	}

	.rest {
		margin-top: 8px;
		font-size: 1.1875rem;
		font-weight: 620;
	}

	.rest a {
		white-space: nowrap;
	}

	figure {
		overflow: hidden;
		margin-top: 8px;
		padding: 26px 28px 28px;
		border-radius: 6px;
		background: var(--sticker);
		color: var(--sticker-ink);
	}

	figcaption {
		margin-bottom: 20px;
		font-size: clamp(1.125rem, 2vw, 1.5rem);
		font-weight: 800;
		font-stretch: 112%;
		line-height: 1.15;
	}

	figure dl {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(8.5rem, 1fr));
		gap: 14px 20px;
	}

	figure dt {
		font-size: 0.875rem;
	}

	figure dd {
		font-weight: 740;
		line-height: 1.3;
	}

	.yours {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
		gap: 28px 36px;
		margin-top: 8px;
	}

	.yours dt {
		font-size: 1.1875rem;
		font-weight: 760;
		font-stretch: 112%;
	}

	.yours dd {
		color: var(--ink-soft);
	}

	.strong {
		font-size: 1.1875rem;
		font-weight: 700;
	}

	.end {
		align-content: center;
		min-height: 80vh;
	}

	.end :global(.command) {
		margin-top: 6px;
	}

	@media (min-width: 1100px) and (hover: hover) {
		.hint {
			display: block;
		}
	}

	@media (max-width: 1099px) {
		.opening {
			min-height: 0;
			padding-block: 56px 20px;
		}

		section {
			padding-block: clamp(52px, 10vh, 90px);
		}

		.end {
			min-height: 0;
		}
	}

	@media (max-width: 640px) {
		.desktop {
			width: 100%;
		}

		.screens {
			padding-bottom: 72px;
		}
	}
</style>
