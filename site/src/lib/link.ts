import { resolve } from '$app/paths';
import { pagePath, type PageName } from './config.ts';
import type { Lang } from './languages.ts';

/** Link to a file of the site, relative to the page: the site works from any folder. */
export const fromRoot = resolve as (path: string) => string;
export const link = (name: PageName, lang: Lang) => fromRoot(pagePath(name, lang).slice(1));
