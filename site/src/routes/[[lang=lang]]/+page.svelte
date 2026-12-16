<script lang="ts">
	import Home from '#lib/pages/Home.svelte';
	import { langOf } from '#lib/languages.ts';
	import type { PageProps } from './$types';

	let { data, params }: PageProps = $props();
</script>

<Home lang={langOf(params.lang)} {...data} />
