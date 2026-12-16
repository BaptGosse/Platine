<script lang="ts">
	import Meta from '#lib/Meta.svelte';
	import Record from '#lib/Record.svelte';
	import { commitUrl, fileUrl } from '#lib/config.ts';
	import { COPY } from '#lib/copy/index.ts';
	import { fill, plural } from '#lib/copy/text.ts';
	import { LANGUAGES, type Lang } from '#lib/languages.ts';
	import { arc } from '#lib/deck.ts';
	import { fromRoot } from '#lib/link.ts';
	import { press, testId } from '#lib/results/grooves.ts';
	import type { Covered, Outcome, Results, TestFile } from '#lib/results/types.ts';

	let { lang, files, coverage, run, history }: { lang: Lang } & Results = $props();

	const text = $derived(COPY[lang].tests);
	const tests = $derived(files.flatMap((file) => file.tests));
	const count = (outcome: Outcome) => tests.filter((test) => test.outcome === outcome).length;
	const total = $derived(tests.length);
	const heading = $derived.by(() => {
		const [passed, failed] = [count('passed'), count('failed')];
		const { none, failed: some, some: part, all } = text.heading;
		return fill(!total ? none : failed ? some : passed === total ? all : part, { passed, failed, total });
	});
	const tag = $derived(LANGUAGES[lang].locale.replace('_', '-'));
	const pressed = $derived(press(files));
	const sides = $derived((['python', 'js'] as const).map((side) => ({ side, files: files.filter((file) => file.side === side) })));
	const outcomes = $derived((['passed', 'failed', 'skipped'] as const).filter((outcome) => count(outcome)));

	let pointed = $state<string | null>(null);
	const groove = $derived(pressed.grooves.find((g) => g.id === pointed));

	const dates = $derived(new Intl.DateTimeFormat(tag, { dateStyle: 'long', timeZone: 'Europe/Paris' }));
	const numbers = $derived(new Intl.NumberFormat(tag, { maximumFractionDigits: 1 }));
	const percents = $derived(new Intl.NumberFormat(tag, { style: 'percent', maximumFractionDigits: 1 }));
	const duration = (ms: number) => (ms < 1 ? '< 1 ms' : ms < 1000 ? `${Math.round(ms)} ms` : `${numbers.format(ms / 1000)} s`);
	const time = (file: TestFile) => duration(file.tests.reduce((sum, test) => sum + test.ms, 0));
	const share = ({ hit, total: all }: Covered) =>
		all ? percents.format(Math.floor((hit / all) * 1000) / 1000) : '';
	const short = (path: string) => path.replace(/^tests\/(js\/)?/, '');
	const verdict = (conclusion: string | undefined) => (conclusion === 'success' || conclusion === 'failure' ? conclusion : 'other');

	/** Opens the track of a groove and brings its test into view. */
	function find(target: Element): boolean {
		const id = target.getAttribute('data-test');
		const row = id ? document.getElementById(id) : null;
		if (!row) return false;
		row.closest('details')?.setAttribute('open', '');
		row.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
		pointed = id;
		return true;
	}
</script>

<Meta title={text.title} description={text.description} page="tests" {lang} />

<div class="page">
	<section class="opening column" data-track>
		<h1>{heading}</h1>
		<p class="lead">{text.lead}</p>
		{#if run}
			<p class="soft">
				{text.last} <time datetime={run.date}>{dates.format(new Date(run.date))}</time>,
				{text.commit} <a href={commitUrl(run.commit)}><code>{run.commit.slice(0, 7)}</code></a>, <a href={run.url}>{text.log}</a>.
			</p>
		{/if}
	</section>

	<Record white pick={find}>
		{#snippet label()}
			<b>{text.label}</b><span>{plural(text.count, total, lang)}</span>
		{/snippet}
		{#snippet grooves()}
			<!-- The list below gives the same names to the keyboard and to screen readers. -->
			<!-- svelte-ignore a11y_no_static_element_interactions -->
			<g
				class="grooves"
				stroke-width={pressed.width * 0.62}
				onpointerover={(event) => (pointed = (event.target as Element).getAttribute('data-test'))}
				onpointerleave={() => (pointed = null)}
			>
				{#each pressed.grooves as g (g.id)}
					<path d={arc(g.radius, g.from, g.to)} class={[g.test.outcome, { pointed: g.id === pointed }]} data-test={g.id} />
				{/each}
			</g>
		{/snippet}
	</Record>
	<p class="visually-hidden">{fill(text.record, { files: files.length, total })}</p>
	<p class="caption" aria-hidden="true">
		{#if groove}<b>{groove.test.name}</b> {short(groove.file.path)}, {duration(groove.test.ms)}{:else if total}{text.point}{/if}
	</p>

	<section class="column" data-track>
		<h2>{text.checks.heading}</h2>
		<ul class="checks">
			{#each Object.entries(text.checks.list) as [id, [name, tool]] (id)}
				{@const result = verdict(run?.checks[id])}
				<li class={result}>
					<span class="what"><b>{name}</b> <span class="soft">{tool}</span></span>
					<span class="result">{text.checks.results[result]}</span>
				</li>
			{/each}
		</ul>
	</section>

	{#each sides as { side, files: tracks } (side)}
		{#if tracks.length}
			<section class="column" data-track>
				<h2>{text.sides[side]}</h2>
				{#if text.names && side === 'python'}<p class="soft">{text.names}</p>{/if}
				<div class="tracks">
					{#each tracks as file (file.path)}
						{@const failed = file.tests.filter((test) => test.outcome === 'failed').length}
						<details open={failed > 0}>
							<summary>
								<span class="file">{short(file.path)}</span>
								<span class="soft">{failed ? `${failed} ${text.outcomes.failed.toLowerCase()}, ` : ''}{plural(text.count, file.tests.length, lang)}</span>
								<span class="soft time">{time(file)}</span>
							</summary>
							<ol>
								{#each file.tests as test, index (index)}
									{@const id = testId(file, index)}
									<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
									<li {id} class={[test.outcome, { pointed: id === pointed }]} onpointerenter={() => (pointed = id)} onpointerleave={() => (pointed = null)}>
										<span class="lamp" aria-hidden="true"></span>
										<span class="test">
											<span class="visually-hidden">{text.outcomes[test.outcome]}:</span>
											{test.name}
											{#if test.detail}<code>{test.detail}</code>{/if}
											{#if test.message}<pre><code>{test.message}</code></pre>{/if}
										</span>
										<span class="soft time">{duration(test.ms)}</span>
									</li>
								{/each}
							</ol>
							<p><a href={fileUrl(file.path)}>{file.path}</a></p>
						</details>
					{/each}
				</div>
			</section>
		{/if}
	{/each}

	{#if coverage.length}
		<section class="column" data-track>
			<h2>{text.coverage.heading}</h2>
			<p>{text.coverage.body}</p>
			<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
			<div class="sheet" role="region" aria-label={text.coverage.heading} tabindex="0">
				<table>
					<thead>
						<tr>{#each text.coverage.columns as column (column)}<th scope="col">{column}</th>{/each}</tr>
					</thead>
					<tbody>
						{#each coverage as file (file.path)}
							{#if file.lines.total}
								<tr>
									<th scope="row">{file.path.replace(/^platine\/(static\/js\/)?/, '')}</th>
									<td>{share(file.lines)}</td>
									<td>{share(file.branches)}</td>
									<td>{share(file.functions)}</td>
								</tr>
							{/if}
						{/each}
					</tbody>
				</table>
			</div>
			<p class="reports">
				<a href={fromRoot('python/html/')} data-sveltekit-reload>{text.coverage.python}</a>
				<a href={fromRoot('js/html/')} data-sveltekit-reload>{text.coverage.js}</a>
			</p>
		</section>
	{/if}

	{#if history.length}
		<section class="column" data-track>
			<h2>{text.history.heading}</h2>
			<ol class="history">
				{#each history as past (past.url)}
					<li class={verdict(past.conclusion)}>
						<span class="lamp" aria-hidden="true"></span>
						<span><a href={past.url}>{past.title}</a> <span class="soft">{dates.format(new Date(past.date))}, {text.history[verdict(past.conclusion)]}</span></span>
					</li>
				{/each}
			</ol>
		</section>
	{/if}
</div>

<style>
	section {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: 18px;
		margin-bottom: 80px;
	}

	.opening {
		gap: 26px;
		margin-bottom: 64px;
		padding-top: clamp(56px, 13vh, 120px);
	}

	h1 {
		font-size: clamp(2.5rem, 4.6vw + 0.75rem, 4.75rem);
	}

	.grooves path {
		fill: none;
		stroke: #efe6e3;
		cursor: pointer;
	}

	.grooves .skipped {
		stroke: #6f6870;
	}

	.grooves .failed {
		stroke: #ff5340;
	}

	.grooves .pointed {
		stroke: var(--sticker);
	}

	.caption {
		position: fixed !important;
		right: var(--gutter);
		bottom: 24px;
		max-width: min(30vw, 25rem);
		color: var(--ink-soft);
		font-size: 0.9375rem;
		text-align: right;
	}

	.caption b {
		display: block;
		color: var(--ink);
	}

	.checks {
		display: grid;
		gap: 10px;
	}

	.checks li {
		display: flex;
		justify-content: space-between;
		gap: 20px;
	}

	.what {
		display: flex;
		flex-wrap: wrap;
		gap: 0 10px;
	}

	.result {
		flex: none;
		align-self: start;
		padding: 2px 12px;
		border-radius: 999px;
		background: var(--accent);
		color: var(--bg);
		font-size: 0.875rem;
		font-weight: 700;
	}

	.failure .result {
		background: var(--sticker);
		color: var(--sticker-ink);
	}

	.other .result {
		background: none;
		box-shadow: inset 0 0 0 1.5px var(--ink-faint);
		color: var(--ink-soft);
	}

	.tracks {
		display: grid;
		gap: 4px;
		margin-inline: -16px;
	}

	details {
		border-radius: 12px;
	}

	details[open] {
		padding-bottom: 16px;
		background: var(--well);
	}

	summary {
		display: flex;
		align-items: baseline;
		gap: 4px 16px;
		padding: 9px 16px;
		border-radius: 12px;
		cursor: pointer;
		list-style: none;
	}

	summary::-webkit-details-marker {
		display: none;
	}

	summary:hover {
		background: var(--well);
	}

	.file {
		flex: 1;
		min-width: 0;
		font-size: 1.1875rem;
		font-weight: 720;
		font-stretch: 108%;
		overflow-wrap: anywhere;
	}

	.time {
		min-width: 4.25rem;
		font-variant-numeric: tabular-nums;
		text-align: right;
		white-space: nowrap;
	}

	details li,
	.history li {
		display: flex;
		gap: 12px;
	}

	details li {
		padding: 5px 16px;
		scroll-margin-block: 30vh;
	}

	details li.pointed {
		background: var(--ink-faint);
	}

	details > p {
		padding: 10px 16px 0;
		font-size: 0.9375rem;
	}

	.lamp {
		flex: none;
		width: 9px;
		height: 9px;
		margin-top: 0.5em;
		border-radius: 50%;
		background: var(--accent);
	}

	.failed .lamp,
	.failure .lamp {
		background: var(--sticker);
		outline: 3px solid rgb(255 226 122 / 0.35);
	}

	.skipped .lamp,
	.other .lamp {
		background: none;
		box-shadow: inset 0 0 0 1.5px var(--ink-soft);
	}

	.test {
		flex: 1;
		min-width: 0;
	}

	.test > code {
		color: var(--ink-soft);
		overflow-wrap: anywhere;
	}

	.test pre {
		margin-top: 8px;
		padding: 12px;
		overflow-x: auto;
		border-radius: 8px;
		background: var(--vinyl);
	}

	.sheet {
		overflow-x: auto;
		border-radius: 14px;
		background: var(--vinyl);
		color: #fff;
	}

	table {
		width: 100%;
		border-collapse: collapse;
		font-variant-numeric: tabular-nums;
	}

	th,
	td {
		padding: 8px 18px;
		font-weight: 400;
		text-align: right;
		white-space: nowrap;
	}

	th:first-child {
		text-align: left;
	}

	thead th {
		padding-top: 18px;
		font-weight: 700;
	}

	tbody tr:last-child > * {
		padding-bottom: 18px;
	}

	.reports {
		display: flex;
		flex-wrap: wrap;
		gap: 6px 24px;
		font-weight: 620;
	}

	.history {
		display: grid;
		gap: 12px;
	}

	@media (max-width: 1099px), (hover: none) {
		.caption {
			display: none;
		}
	}
</style>
