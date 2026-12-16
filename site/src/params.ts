import { defineParams } from '@sveltejs/kit/params';
import { isLang, type Lang } from '#lib/languages.ts';

export const params = defineParams({
	/** English has no folder of its own. */
	lang: (param): Exclude<Lang, 'en'> | undefined => (isLang(param) && param !== 'en' ? param : undefined)
});
