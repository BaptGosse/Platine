<script lang="ts">
	import '../app.css';
	import palette from 'bootstrap-icons/icons/palette.svg?raw';
	import type { Snippet } from 'svelte';
	import { asset } from '$app/paths';
	import { page } from '$app/state';
	import mark from '$platine/brand/mark.svg';
	import Flag from '#lib/Flag.svelte';
	import Icon from '#lib/Icon.svelte';
	import Menu from '#lib/Menu.svelte';
	import { NAME, PAGES, REPOSITORY_URL, type PageName } from '#lib/config.ts';
	import { COPY } from '#lib/copy/index.ts';
	import { CODES, LANGUAGES, langOf, type Lang } from '#lib/languages.ts';
	import { fromRoot, link } from '#lib/link.ts';
	import { isTheme, THEME_NAMES, THEMES, type Theme } from '#lib/themes.ts';

	let { children }: { children: Snippet } = $props();

	const lang = $derived(langOf(page.url.pathname.split('/').find((part) => langOf(part) === part)));
	const name = $derived<PageName>(PAGES.find((known) => known && page.route.id?.endsWith(`/${known}`)) ?? '');
	const text = $derived(COPY[lang].chrome);
	const href = (to: PageName, code: Lang = lang) => link(to, code);
	const links = $derived([
		{ to: 'install' as const, label: text.install },
		{ to: 'tests' as const, label: text.tests }
	]);

	let theme = $state<Theme>('white');

	const store = (key: string, value: string | null) => {
		try {
			if (value === null) localStorage.removeItem(key);
			else localStorage.setItem(key, value);
		} catch {
			return;
		}
	};
	const ofSystem = (): Theme => (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'white');

	/** Same rule as in the application: picking the theme of the system goes back to following it. */
	function pickTheme(name: Theme) {
		const root = document.documentElement;
		if (name === ofSystem()) delete root.dataset['theme'];
		else root.dataset['theme'] = name;
		store('site:theme', name === ofSystem() ? null : name);
		paint();
	}

	function paint() {
		const picked = document.documentElement.dataset['theme'];
		theme = isTheme(picked) ? picked : ofSystem();
		for (const meta of document.querySelectorAll<HTMLMetaElement>('meta[name="theme-color"]')) {
			meta.content = THEMES[isTheme(picked) ? picked : meta.dataset['scheme'] === 'dark' ? 'dark' : 'white'].color;
		}
	}

	$effect(() => {
		paint();
		const system = matchMedia('(prefers-color-scheme: dark)');
		system.addEventListener('change', paint);
		return () => system.removeEventListener('change', paint);
	});

	$effect(() => {
		document.documentElement.lang = LANGUAGES[lang].tag;
	});
</script>

<svelte:head>
	<script src={asset('boot.js')} data-languages={lang === 'en' && page.route.id ? CODES.join(' ') : undefined}></script>
	<link rel="icon" href={fromRoot('icon.svg')} type="image/svg+xml" />
	<link rel="icon" href={fromRoot('icon.png')} type="image/png" sizes="192x192" />
	<link rel="apple-touch-icon" href={fromRoot('apple-touch-icon.png')} />
</svelte:head>

<a class="skip" href="#content">{text.skip}</a>

<header class="page">
	<div class="bar">
		<a class="wordmark" href={href('')} aria-label={NAME}><img src={mark} alt="" width="34" height="34" />{NAME}</a>
		<nav aria-label={text.main}>
			{#each links as { to, label } (to)}
				<a href={href(to)} aria-current={name === to ? 'page' : undefined}>{label}</a>
			{/each}
			<a href={REPOSITORY_URL}>GitHub</a>
		</nav>
		<div class="tools">
			<Menu label={text.theme} value={text.themes[theme]} compact>
				{#snippet icon()}<Icon svg={palette} />{/snippet}
				{#each THEME_NAMES as code (code)}
					<li>
						<button type="button" aria-pressed={code === theme} onclick={() => pickTheme(code)}>
							<span class="swatch" style:background={THEMES[code].color}></span>{text.themes[code]}
						</button>
					</li>
				{/each}
			</Menu>
			<!-- Plain links: they work without JavaScript, and search engines follow them. -->
			<Menu label={text.choose} value={LANGUAGES[lang].name}>
				{#snippet icon()}<Flag {lang} />{/snippet}
				{#each CODES as code (code)}
					{@const language = LANGUAGES[code]}
					<li>
						<a href={href(name, code)} hreflang={language.tag} lang={language.tag} aria-current={code === lang ? 'true' : undefined} onclick={() => store('site:language', code)}>
							<Flag lang={code} />{language.name}
						</a>
					</li>
				{/each}
			</Menu>
		</div>
	</div>
</header>

<main id="content" tabindex="-1">{@render children()}</main>

<footer class="page">
	<div class="column">
		<nav aria-label={text.more}>
			<a href={href('')}>{text.home}</a>
			{#each links as { to, label } (to)}<a href={href(to)}>{label}</a>{/each}
			<a href={REPOSITORY_URL}>{text.source}</a>
			<a href={href('legal')} aria-current={name === 'legal' ? 'page' : undefined}>{text.legal}</a>
		</nav>
		<p>{text.rights} {text.licence}</p>
	</div>
</footer>

<style>
	.skip {
		position: absolute;
		top: -4rem;
		left: var(--gutter);
		z-index: 5;
		padding: 0.5rem 1rem;
		border-radius: 999px;
		background: var(--ink);
		color: var(--bg);
	}

	.skip:focus {
		top: 0.5rem;
	}

	main:focus {
		outline: none;
	}

	header {
		z-index: 2;
		padding-top: 24px;
	}

	.bar {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 10px 28px;
		max-width: 46rem;
	}

	.wordmark {
		display: inline-flex;
		align-items: center;
		gap: 10px;
		font-size: 1.375rem;
		font-weight: 850;
		font-stretch: 125%;
		letter-spacing: -0.015em;
		text-decoration: none;
	}

	nav {
		display: flex;
		flex-wrap: wrap;
		gap: 4px 22px;
	}

	nav a {
		padding-block: 4px;
		font-weight: 620;
		text-decoration-color: transparent;
	}

	nav a:hover,
	nav a[aria-current] {
		text-decoration-color: currentColor;
	}

	.tools {
		display: flex;
		align-items: center;
		gap: 14px;
		margin-left: auto;
	}

	.swatch {
		width: 16px;
		height: 16px;
		border-radius: 50%;
		box-shadow: 0 0 0 1.5px rgb(255 255 255 / 0.5);
	}

	footer {
		padding-block: 40px 48px;
		font-size: 0.9375rem;
	}

	footer .column {
		display: grid;
		gap: 14px;
		padding-top: 26px;
		border-top: 1.5px solid var(--ink-faint);
		color: var(--ink-soft);
	}

	@media (max-width: 640px) {
		header nav {
			order: 1;
			width: 100%;
		}
	}
</style>
