<script lang="ts">
	import zh from 'country-flag-icons/string/3x2/CN';
	import de from 'country-flag-icons/string/3x2/DE';
	import da from 'country-flag-icons/string/3x2/DK';
	import es from 'country-flag-icons/string/3x2/ES';
	import fr from 'country-flag-icons/string/3x2/FR';
	import en from 'country-flag-icons/string/3x2/GB';
	import it from 'country-flag-icons/string/3x2/IT';
	import nl from 'country-flag-icons/string/3x2/NL';
	import ru from 'country-flag-icons/string/3x2/RU';
	import type { Lang } from './languages.ts';

	let { lang }: { lang: Lang } = $props();

	/** Pictures rather than emoji: Windows has no flag in its emoji font. */
	const FLAGS: Record<Lang, string> = { en, fr, de, nl, it, es, da, ru, zh };
</script>

<img src={`data:image/svg+xml,${encodeURIComponent(FLAGS[lang])}`} alt="" width="21" height="14" />

<style>
	img {
		flex: none;
		border-radius: 2.5px;
		box-shadow: 0 0 0 1px rgb(128 128 128 / 0.35);
	}
</style>
