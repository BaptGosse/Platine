import { CHART, IMAGE, REPOSITORY_URL } from './config.ts';

export const COMMANDS = {
	run: `podman run --rm -p 127.0.0.1:8320:8320 ${IMAGE}`,
	compose: `git clone ${REPOSITORY_URL}\ncd Platine\nmake up`,
	tool: `uv tool install git+${REPOSITORY_URL}\nplatine download "LINK" -o ~/Music`,
	helm: `helm install platine ${CHART} -n platine --create-namespace`,
	update: `podman pull ${IMAGE}`
};
