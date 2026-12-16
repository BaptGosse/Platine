// Before the first paint: the theme picked with the header button, then the language of the visitor.
// Both choices stay in the browser, no cookie is set.
try {
	const script = document.currentScript;
	const theme = localStorage.getItem('site:theme');
	if (['red', 'white', 'dark'].includes(theme)) document.documentElement.dataset.theme = theme;
	// Only on the English home page, which is the address people type.
	const codes = script.dataset.languages?.split(' ');
	if (codes) {
		const chosen = localStorage.getItem('site:language') ?? navigator.languages.map((tag) => tag.slice(0, 2).toLowerCase()).find((code) => codes.includes(code));
		if (chosen !== 'en' && codes.includes(chosen)) location.replace(`${location.pathname.replace(/\/?$/, '/')}${chosen}/${location.search}${location.hash}`);
	}
} catch {
	/* Without storage, the page follows the system and keeps the language of its address. */
}
