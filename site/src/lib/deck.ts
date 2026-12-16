/**
 * Geometry of the record and its tonearm. The unit is a hundredth of the radius of the record, the
 * origin its centre. The needle goes from the edge to the label as the page is read.
 */
export const EDGE = 96;
export const LABEL = 35;
export const PIVOT = { x: 12, y: 142 };
export const ARM = 124;
/** Turns of the record from the top of a page to its end. */
export const TURNS = 4;

const DEG = 180 / Math.PI;
const reach = Math.hypot(PIVOT.x, PIVOT.y);

/** Angle of the arm, in degrees from the vertical, when its needle is at `radius`. */
export function armAngle(radius: number): number {
	const toCentre = Math.atan2(-PIVOT.x, PIVOT.y) * DEG;
	const opening = Math.acos((ARM ** 2 + reach ** 2 - radius ** 2) / (2 * ARM * reach)) * DEG;
	return toCentre - opening;
}

export const radiusAt = (progress: number) => EDGE - Math.min(1, Math.max(0, progress)) * (EDGE - LABEL);
export const progressAt = (radius: number) => Math.min(1, Math.max(0, (EDGE - radius) / (EDGE - LABEL)));

/** Path of an arc centred on the record. Angles are in degrees, clockwise from the top. */
export function arc(radius: number, from: number, to: number): string {
	const point = (angle: number) => `${(radius * Math.sin(angle / DEG)).toFixed(3)} ${(-radius * Math.cos(angle / DEG)).toFixed(3)}`;
	return `M${point(from)}A${radius.toFixed(3)} ${radius.toFixed(3)} 0 ${to - from > 180 ? 1 : 0} 1 ${point(to)}`;
}
