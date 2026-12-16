import compose from '#lib/files/compose.yaml?raw';

export const prerender = true;

/** The Compose file of the install page, to download with curl. */
export const GET = () => new Response(compose, { headers: { 'content-type': 'text/yaml; charset=utf-8' } });
