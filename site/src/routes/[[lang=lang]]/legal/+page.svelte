<script lang="ts">
	import Legal from '#lib/pages/Legal.svelte';
	import { langOf } from '#lib/languages.ts';
	import type { PageProps } from './$types';

	let { params }: PageProps = $props();
</script>

<Legal lang={langOf(params.lang)} />
