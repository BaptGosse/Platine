<script lang="ts">
	import Command from '#lib/Command.svelte';
	import compose from '#lib/files/compose.yaml?raw';
	import Meta from '#lib/Meta.svelte';
	import Record from '#lib/Record.svelte';
	import { COMMANDS } from '#lib/commands.ts';
	import { COPY } from '#lib/copy/index.ts';
	import type { Lang } from '#lib/languages.ts';

	let { lang }: { lang: Lang } = $props();

	const text = $derived(COPY[lang].install);
	const words = $derived(COPY[lang].copy);
</script>

<Meta title={text.title} description={text.description} page="install" {lang} />

<div class="page">
	<section class="opening column" data-track>
		<h1>{text.heading}</h1>
		<p class="lead">{text.lead}</p>
	</section>

	<Record>
		{#snippet label()}<b>Platine</b><span>320 kbps</span>{/snippet}
	</Record>

	<section class="column" data-track>
		<h2>{text.container.heading}</h2>
		<Command text={COMMANDS.run} {words} />
		<p>{text.container.body}</p>
	</section>

	<section class="column" data-track>
		<h2>{text.keep.heading}</h2>
		<p>{text.keep.body}</p>
		<Command text={COMMANDS.compose} {words} />
		<details>
			<summary>{text.keep.file}</summary>
			<Command text={compose} {words} />
		</details>
	</section>

	<section class="column" data-track>
		<h2>{text.kubernetes.heading}</h2>
		<p>{text.kubernetes.body}</p>
		<Command text={COMMANDS.kubernetes} {words} />
	</section>

	<section class="column" data-track>
		<h2>{text.verify.heading}</h2>
		<p>{text.verify.body}</p>
		<Command text={COMMANDS.verify} {words} />
	</section>

	<aside class="column">
		<h2>{text.warning.heading}</h2>
		<p>{text.warning.body}</p>
	</aside>

	<section class="column" data-track>
		<h2>{text.terminal.heading}</h2>
		<p>{text.terminal.body}</p>
		<Command text={COMMANDS.tool} {words} />
	</section>

	<section class="column" data-track>
		<h2>{text.phone.heading}</h2>
		<p>{text.phone.body}</p>
	</section>

	<section class="settings" data-track>
		<h2>{text.settings.heading}</h2>
		<p>{text.settings.body}</p>
		<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
		<div class="sheet" role="region" aria-label={text.settings.heading} tabindex="0">
			<table>
				<thead>
					<tr>{#each text.settings.columns as column (column)}<th scope="col">{column}</th>{/each}</tr>
				</thead>
				<tbody>
					{#each text.settings.list as [name, value, role] (name)}
						<tr>
							<th scope="row"><code>{name}</code></th>
							<td>{#if value}<code>{value}</code>{:else}{text.settings.none}{/if}</td>
							<td>{role}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	</section>

	<section class="column" data-track>
		<h2>{text.broken.heading}</h2>
		<p>{text.broken.body}</p>
		<Command text={COMMANDS.update} {words} />
	</section>
</div>

<style>
	section,
	aside {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: 16px;
		margin-bottom: 72px;
	}

	.opening {
		gap: 24px;
		padding-top: clamp(56px, 13vh, 120px);
	}

	h2 {
		font-size: clamp(1.5rem, 1.6vw + 0.75rem, 2.125rem);
	}

	aside {
		gap: 8px;
		padding: 22px 26px 24px;
		border-radius: 6px;
		background: var(--sticker);
		color: var(--sticker-ink);
	}

	aside h2 {
		color: inherit;
		font-size: 1.375rem;
	}

	details {
		min-width: 0;
	}

	summary {
		width: fit-content;
		font-weight: 640;
		text-decoration: underline;
		text-decoration-thickness: 0.08em;
		text-underline-offset: 0.18em;
		cursor: pointer;
	}

	details[open] summary {
		margin-bottom: 12px;
	}

	.settings {
		max-width: 58rem;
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
	}

	th,
	td {
		padding: 11px 20px;
		font-weight: 400;
		text-align: left;
		vertical-align: baseline;
	}

	thead th {
		padding-top: 18px;
		font-weight: 700;
	}

	tbody tr:last-child > * {
		padding-bottom: 18px;
	}

	td:last-child {
		min-width: 16rem;
	}
</style>
