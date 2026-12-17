import { expect, test } from 'bun:test';
import { COMMANDS } from '../src/lib/commands.ts';
import { CHART_VERSION, HELM_REPOSITORY, ISSUER, SIGNER } from '../src/lib/config.ts';

const compose = Bun.YAML.parse(await Bun.file('src/lib/files/compose.yaml').text()) as { services: { platine: Record<string, unknown> } };
const own = Bun.YAML.parse(await Bun.file('../compose.yaml').text()) as typeof compose;

test('the Compose file of the website is as locked down as the one of the repository', () => {
	const { image, ...service } = compose.services.platine;
	expect(image).toBe('ghcr.io/baptgosse/platine:latest');
	for (const key of ['read_only', 'tmpfs', 'cap_drop', 'security_opt', 'restart']) expect([key, service[key]]).toEqual([key, own.services.platine[key]]);
	expect(service['ports']).toEqual(['127.0.0.1:8320:8320']);
});

test('every command exists for Docker and for Podman', () => {
	for (const commands of [COMMANDS.run, COMMANDS.compose, COMMANDS.update]) {
		expect(Object.keys(commands)).toEqual(['Docker', 'Podman']);
		expect(commands.Podman).toBe(commands.Docker.replaceAll('docker ', 'podman '));
	}
	expect(COMMANDS.compose.Docker).toContain('/compose.yaml\n');
});

test('the signature commands name the workflow that really signs, and the key that really signs the chart', async () => {
	const workflow = await Bun.file('../.github/workflows/ci.yml').text();
	expect(workflow).toContain(`IDENTITY: ${SIGNER}`);
	expect(workflow).toContain(`ISSUER: ${ISSUER}`);
	const chart = Bun.YAML.parse(await Bun.file('../charts/platine/Chart.yaml').text()) as { annotations: Record<string, string> };
	const key = Bun.YAML.parse(chart.annotations['artifacthub.io/signKey'] ?? '') as { fingerprint: string; url: string };
	expect(key.url).toBe(`${HELM_REPOSITORY}/baptgosse.asc`);
	for (const lang of ['en', 'fr', 'de', 'es', 'it', 'nl', 'da', 'ru', 'zh']) {
		const copy = (await Bun.file(`src/lib/copy/${lang}.json`).json()) as { install: { verify: { body: string } } };
		expect(copy.install.verify.body).toContain(key.fingerprint.replace(/(.{4})(?!$)/g, '$1 '));
	}
	const { Image, Chart, Helm } = COMMANDS.verify;
	for (const command of [Image, Chart]) {
		expect(command).toContain(`--certificate-identity ${SIGNER}`);
		expect(command).toContain(`--certificate-oidc-issuer ${ISSUER}`);
	}
	expect(Chart).toContain(`charts/platine:${CHART_VERSION}`);
	expect(Helm).toContain('--verify --keyring baptgosse.gpg');
});
