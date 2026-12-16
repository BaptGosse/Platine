import { expect, test } from 'bun:test';
import { COMMANDS } from '../src/lib/commands.ts';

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
