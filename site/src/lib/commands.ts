import { CHART, CHART_VERSION, HELM_REPOSITORY, IMAGE, ISSUER, REPOSITORY_URL, SIGNER, SITE_URL } from './config.ts';

/** A command, or the same one for several tools. */
export type Commands = string | Record<string, string>;

/** Docker and Podman take the same arguments. */
const engines = (command: (engine: string) => string) => ({ Docker: command('docker'), Podman: command('podman') });

const cosign = (reference: string) =>
	`cosign verify ${reference} \\\n  --certificate-identity ${SIGNER} \\\n  --certificate-oidc-issuer ${ISSUER}`;

export const COMMANDS = {
	run: engines((engine) => `${engine} run --rm -p 127.0.0.1:8320:8320 ${IMAGE}`),
	compose: engines((engine) => `curl -O ${SITE_URL}/compose.yaml\n${engine} compose up -d`),
	kubernetes: {
		Helm: `helm install platine ${CHART} -n platine --create-namespace`,
		kubectl: `kubectl create namespace platine\nkubectl apply -n platine -f ${SITE_URL}/kubernetes.yaml`
	},
	verify: {
		Image: `${cosign(IMAGE + ':latest')}\ngh attestation verify oci://${IMAGE}:latest --repo BaptGosse/Platine`,
		Chart: cosign(`${CHART.replace('oci://', '')}:${CHART_VERSION}`),
		Helm: `curl -fsSLO ${HELM_REPOSITORY}/baptgosse.gpg\nhelm pull platine --repo ${HELM_REPOSITORY} --version ${CHART_VERSION} --verify --keyring baptgosse.gpg`
	},
	tool: `uv tool install git+${REPOSITORY_URL}\nplatine download "LINK" -o ~/Music\nplatine download --browser firefox "https://music.youtube.com/playlist?list=LM"`,
	update: engines((engine) => `${engine} pull ${IMAGE}`)
} satisfies Record<string, Commands>;
