<script lang="ts">
	let { svg }: { svg: string } = $props();
</script>

<!-- eslint-disable-next-line svelte/no-at-html-tags -- icons of the bootstrap-icons package -->
<span aria-hidden="true">{@html svg}</span>

<style>
	span {
		display: inline-flex;
	}

	span :global(svg) {
		width: 1em;
		height: 1em;
	}
</style>
