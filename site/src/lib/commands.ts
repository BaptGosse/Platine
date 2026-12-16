import { CHART, IMAGE, REPOSITORY_URL, SITE_URL } from './config.ts';

/** A command, or the same one for several tools. */
export type Commands = string | Record<string, string>;

/** Docker and Podman take the same arguments. */
const engines = (command: (engine: string) => string) => ({ Docker: command('docker'), Podman: command('podman') });

export const COMMANDS = {
	run: engines((engine) => `${engine} run --rm -p 127.0.0.1:8320:8320 ${IMAGE}`),
	compose: engines((engine) => `curl -O ${SITE_URL}/compose.yaml\n${engine} compose up -d`),
	kubernetes: {
		Helm: `helm install platine ${CHART} -n platine --create-namespace`,
		kubectl: `kubectl create namespace platine\nkubectl apply -n platine -f ${SITE_URL}/kubernetes.yaml`
	},
	tool: `uv tool install git+${REPOSITORY_URL}\nplatine download "LINK" -o ~/Music`,
	update: engines((engine) => `${engine} pull ${IMAGE}`)
} satisfies Record<string, Commands>;
