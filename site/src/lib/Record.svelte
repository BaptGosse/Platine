<script lang="ts">
	import type { Snippet } from 'svelte';
	import { armAngle, EDGE, LABEL, PIVOT, ARM, progressAt, radiusAt, TURNS } from '#lib/deck.ts';

	let {
		white = false,
		tracks = '[data-track]',
		label,
		grooves,
		pick
	}: {
		/** A test pressing has a plain white label. */
		white?: boolean;
		/** Parts of the page drawn as tracks on the record. */
		tracks?: string;
		label: Snippet;
		/** Drawn over the record, in the units of deck.ts. */
		grooves?: Snippet;
		/** Called with what was clicked on the record; returns true when it dealt with it. */
		pick?: (target: Element) => boolean;
	} = $props();

	let disc = $state<HTMLElement>();
	let gaps = $state<number[]>([]);
	let held = $state(false);

	const room = () => document.documentElement.scrollHeight - innerHeight;

	/** The gaps between two tracks sit where the needle is when each part of the page begins. */
	function press() {
		gaps = [...document.querySelectorAll<HTMLElement>(tracks)]
			.slice(1)
			.map((part) => radiusAt((part.getBoundingClientRect().top + scrollY - innerHeight / 2) / room()))
			.filter((radius) => radius > LABEL + 2 && radius < EDGE - 2);
	}

	$effect(() => {
		const observer = new ResizeObserver(press);
		observer.observe(document.body);
		return () => observer.disconnect();
	});

	/** Turning the record by hand moves the page by the same amount, and it keeps its momentum. */
	function grab(event: PointerEvent) {
		if (!disc || event.pointerType === 'touch' || event.button !== 0) return;
		event.preventDefault();
		const box = disc.getBoundingClientRect();
		const centre = { x: box.left + box.width / 2, y: box.top + box.height / 2 };
		const at = (e: PointerEvent) => Math.atan2(e.clientY - centre.y, e.clientX - centre.x);
		const perRadian = room() / (TURNS * 2 * Math.PI);
		const start = { angle: at(event), time: event.timeStamp };
		const target = event.currentTarget as HTMLElement;
		const clicked = event.target as Element;
		let last = start;
		let turned = 0;
		let speed = 0;
		held = true;
		target.setPointerCapture(event.pointerId);

		const move = (e: PointerEvent) => {
			let delta = at(e) - last.angle;
			if (delta > Math.PI) delta -= 2 * Math.PI;
			if (delta < -Math.PI) delta += 2 * Math.PI;
			speed = delta / Math.max(1, e.timeStamp - last.time);
			last = { angle: at(e), time: e.timeStamp };
			turned += Math.abs(delta);
			scrollBy({ top: delta * perRadian, behavior: 'instant' });
		};
		const release = (e: PointerEvent) => {
			held = false;
			target.removeEventListener('pointermove', move);
			target.removeEventListener('pointerup', release);
			target.removeEventListener('pointercancel', release);
			if (turned < 0.02) {
				if (pick?.(clicked)) return;
				// A click puts the needle there.
				const radius = (Math.hypot(e.clientX - centre.x, e.clientY - centre.y) / (box.width / 2)) * 100;
				const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
				if (radius > LABEL && radius < 100) scrollTo({ top: progressAt(radius) * room(), behavior: calm ? 'instant' : 'smooth' });
				return;
			}
			if (e.timeStamp - last.time > 60) return;
			let before = performance.now();
			const coast = (now: number) => {
				if (held || Math.abs(speed) < 0.0001) return;
				scrollBy({ top: speed * (now - before) * perRadian, behavior: 'instant' });
				speed *= 0.95 ** ((now - before) / 16);
				before = now;
				requestAnimationFrame(coast);
			};
			requestAnimationFrame(coast);
		};
		target.addEventListener('pointermove', move);
		target.addEventListener('pointerup', release);
		target.addEventListener('pointercancel', release);
	}
</script>

<div class="deck" aria-hidden="true">
	<div class="platter">
		<!-- The keyboard already scrolls the page: the record is one more way to do it. -->
		<!-- svelte-ignore a11y_no_static_element_interactions -->
		<div class={['disc', { held }]} bind:this={disc} onpointerdown={grab}>
			<svg viewBox="-100 -100 200 200">
				{#each gaps as radius (radius)}<circle class="gap" r={radius} />{/each}
				{@render grooves?.()}
			</svg>
			<div class={['label', { white }]}>{@render label()}</div>
		</div>
		<div class="sheen"></div>
		<svg class="arm" viewBox="-100 -100 200 280" style:--from={`${armAngle(EDGE)}deg`} style:--to={`${armAngle(LABEL)}deg`}>
			<g transform={`translate(${PIVOT.x} ${PIVOT.y})`}>
				<circle class="base" r="15" />
				<g class="swing">
					<g class="drop">
						<path class="tube" d={`M0 22V${-ARM + 16}`} />
						<rect class="weight" x="-5.5" y="14" width="11" height="15" rx="2" />
						<path class="shell" d={`M-3.2 ${-ARM + 20}h6.4l1.2 ${-14}-2.6 ${-5.4}h-3.6l-2.6 5.4z`} />
						<circle class="needle" cy={-ARM} r="1" />
					</g>
				</g>
				<circle class="hub" r="7" />
			</g>
		</svg>
	</div>
</div>

<style>
	.deck {
		--size: min(56vw, 820px, 82vh);
		position: fixed;
		inset: 0;
		z-index: 0;
		overflow: clip;
		pointer-events: none;
	}

	.platter {
		position: absolute;
		top: calc(var(--size) * -0.13);
		right: calc(var(--size) * -0.27);
		width: var(--size);
		aspect-ratio: 1;
	}

	.disc,
	.sheen {
		position: absolute;
		inset: 0;
		border-radius: 50%;
	}

	.disc {
		background:
			radial-gradient(circle, transparent 0 34%, rgb(255 255 255 / 0.05) 34.2%, transparent 35%),
			repeating-radial-gradient(circle, var(--vinyl) 0 2px, var(--groove) 3px 4px);
		box-shadow: inset 0 0 0 4px var(--vinyl);
		pointer-events: auto;
		cursor: grab;
		touch-action: pan-y;
		user-select: none;
	}

	.disc.held {
		cursor: grabbing;
	}

	.disc > svg {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
	}

	.gap {
		fill: none;
		stroke: var(--vinyl);
		stroke-width: 1.8;
	}

	.label {
		position: absolute;
		inset: 33%;
		display: grid;
		align-content: center;
		justify-items: center;
		border-radius: 50%;
		background: var(--sticker);
		color: var(--sticker-ink);
		font-size: calc(var(--size) / 100);
		text-align: center;
	}

	/* Printed under the hole, at the scale of the record. */
	.label > :global(b) {
		margin-top: 4em;
		font-size: 3.5em;
		font-weight: 850;
		font-stretch: 125%;
		line-height: 1.1;
		letter-spacing: -0.02em;
	}

	.label.white > :global(b) {
		margin-top: 5.2em;
		font-size: 2.45em;
		letter-spacing: 0;
	}

	.label > :global(span) {
		font-size: 2.2em;
		font-weight: 560;
		font-stretch: 120%;
		line-height: 1.3;
	}

	.label.white {
		background: #f6f3f2;
		color: #1c1a1d;
	}

	/* The hole for the spindle shows the page through. */
	.label::after {
		content: '';
		position: absolute;
		inset: 45%;
		border-radius: 50%;
		background: var(--bg);
	}

	/* The light stays where the lamp is while the record turns. */
	.sheen {
		background: conic-gradient(
			from 20deg,
			transparent 0 6%,
			rgb(255 255 255 / 0.13) 11%,
			transparent 17% 50%,
			rgb(255 255 255 / 0.1) 61%,
			transparent 67%
		);
	}

	.arm {
		position: absolute;
		top: 0;
		left: 0;
		width: 100%;
		filter: drop-shadow(0 6px 6px rgb(0 0 0 / 0.35));
	}

	.base {
		fill: var(--vinyl);
	}

	.hub {
		fill: var(--arm);
	}

	.tube {
		fill: none;
		stroke: var(--arm);
		stroke-width: 2.6;
		stroke-linecap: round;
	}

	.weight,
	.shell {
		fill: var(--arm-dark);
	}

	.needle {
		fill: var(--sticker);
	}

	.swing {
		rotate: var(--from);
	}

	.drop {
		animation: drop 1.1s cubic-bezier(0.3, 0, 0.2, 1) 0.25s backwards;
	}

	@keyframes drop {
		from {
			rotate: -13deg;
		}
	}

	@supports ((animation-timeline: scroll()) and (animation-range: 0% 100%)) {
		.swing {
			animation: swing linear both;
			animation-timeline: scroll(root);
		}

		.disc {
			animation: turn linear both;
			animation-timeline: scroll(root);
		}
	}

	@keyframes swing {
		to {
			rotate: var(--to);
		}
	}

	@keyframes turn {
		to {
			rotate: 1440deg;
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.drop,
		.disc {
			animation: none;
		}
	}

	/* Below the opening on small screens: the lower half of the record, and its arm. */
	@media (max-width: 1099px) {
		.deck {
			--size: min(92vw, 540px);
			position: relative;
			inset: auto;
			height: calc(var(--size) * 1.16);
			margin-inline: calc(-1 * var(--gutter));
		}

		.platter {
			top: calc(var(--size) * -0.2);
			right: auto;
			left: 50%;
			translate: -50% 0;
		}

		.disc {
			pointer-events: none;
		}
	}
</style>
