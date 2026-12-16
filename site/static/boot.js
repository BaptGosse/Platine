// Before the first paint: the theme picked in the header, then the language of the visitor. Without a
// choice, the page follows the system, and the browser: white and English when they say nothing.
// Both choices stay in the browser, no cookie is set.
try {
	const script = document.currentScript;
	const theme = localStorage.getItem('site:theme');
	if (['white', 'red', 'dark'].includes(theme)) document.documentElement.dataset.theme = theme;
	// English pages know the other languages: they send each visitor to the same page in theirs.
	const codes = script.dataset.languages?.split(' ');
	if (codes) {
		const chosen = localStorage.getItem('site:language') ?? navigator.languages.map((tag) => tag.slice(0, 2).toLowerCase()).find((code) => codes.includes(code));
		if (chosen !== 'en' && codes.includes(chosen)) {
			const root = new URL('.', script.src).pathname;
			location.replace(`${root}${chosen}/${location.pathname.slice(root.length)}${location.search}${location.hash}`);
		}
	}
} catch {
	/* Without storage, the page follows the system and keeps the language of its address. */
}
