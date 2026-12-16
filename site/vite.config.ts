import { fileURLToPath } from 'node:url';
import adapter from '@sveltejs/adapter-static';
import { enhancedImages } from '@sveltejs/enhanced-img';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	plugins: [
		enhancedImages(),
		sveltekit({
			adapter: adapter({ fallback: '404.html' }),
			// Relative links: the site works at platine.baptgosse.eu and at baptgosse.github.io/Platine.
			paths: { relative: true },
			prerender: {
				handleHttpError: ({ path, message }) => {
					// The coverage reports join the site after its build, in the CI.
					if (!/\/(python|js)\/html\//.test(path)) throw new Error(message);
				}
			},
			csp: {
				mode: 'hash',
				directives: {
					'default-src': ['self'],
					'img-src': ['self', 'data:'],
					'style-src': ['self', 'unsafe-inline'],
					'script-src': ['self'],
					'base-uri': ['self'],
					'form-action': ['self']
				}
			}
		})
	],
	// Logo, font, screenshots and legal texts are the ones of the application.
	resolve: { alias: { $platine: fileURLToPath(new URL('../platine/static', import.meta.url)) } },
	server: { fs: { allow: ['..'] } }
});
