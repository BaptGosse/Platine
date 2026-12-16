<script lang="ts">
	import Install from '#lib/pages/Install.svelte';
	import { langOf } from '#lib/languages.ts';
	import type { PageProps } from './$types';

	let { params }: PageProps = $props();
</script>

<Install lang={langOf(params.lang)} />
