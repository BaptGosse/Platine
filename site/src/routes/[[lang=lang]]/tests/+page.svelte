<script lang="ts">
	import Tests from '#lib/pages/Tests.svelte';
	import { langOf } from '#lib/languages.ts';
	import type { PageProps } from './$types';

	let { data, params }: PageProps = $props();
</script>

<Tests lang={langOf(params.lang)} {...data} />
