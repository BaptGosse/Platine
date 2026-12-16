import { readFileSync } from 'node:fs';

export const prerender = true;

/** The icon of the application, at an address that never changes: search engines keep it. */
export const GET = () => new Response(new Uint8Array(readFileSync('../platine/static/brand/app-icon.svg')), { headers: { 'content-type': 'image/svg+xml' } });
