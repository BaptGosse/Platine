import type { Lang } from './languages.ts';

export const NAME = 'Platine';
export const PUBLISHER = 'Baptiste Gosselin';
/** The host of the site, as French law asks for it. */
export const HOST = 'GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA';
export const SITE_URL = 'https://platine.baptgosse.eu';
export const REPOSITORY_URL = 'https://github.com/BaptGosse/Platine';
export const IMAGE = 'ghcr.io/baptgosse/platine';
export const CHART = 'oci://ghcr.io/baptgosse/charts/platine';
export const CHART_VERSION = '2.0.6';
export const HELM_REPOSITORY = 'https://helm.baptgosse.eu';
/** The certificate of a keyless signature names the workflow that made it. */
export const SIGNER = `${REPOSITORY_URL}/.github/workflows/ci.yml@refs/heads/main`;
export const ISSUER = 'https://token.actions.githubusercontent.com';

export const fileUrl = (path: string) => `${REPOSITORY_URL}/blob/main/${path}`;
export const commitUrl = (commit: string) => `${REPOSITORY_URL}/commit/${commit}`;

export const PAGES = ['', 'install', 'tests', 'legal'] as const;
export type PageName = (typeof PAGES)[number];

/** Address of a page from the root of the site: `/`, `/install/`, `/fr/install/`... */
export const pagePath = (name: PageName, lang: Lang) => `/${[lang === 'en' ? '' : lang, name].filter(Boolean).map((part) => `${part}/`).join('')}`;
