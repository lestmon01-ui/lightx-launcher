<script setup lang="ts">
import { bannerSeed, rng } from '~/utils/banner'

// LightX background scene: obsidian gradient, drifting spectrum aurora, a fine diagonal light
// lattice, floating prism-beam X marks and a slow diagonal light sweep. A cyan/violet glow sits
// behind the play button (`anchor`): it grows with launch progress and brightens while playing.
// Pure CSS/SVG with GPU-friendly transforms – no canvas and no idle work.
const props = withDefaults(
  defineProps<{
    mode?: 'idle' | 'starting' | 'running'
    /** Gesamtfortschritt beim Start, 0–100. */
    progress?: number
    /** Element, hinter dem der Schein sitzt (der Spielen-Knopf). */
    anchor?: HTMLElement | null
    /** Ganze Fläche füllen (Seiten-Hintergrund) statt eines Kopfbereichs. */
    fill?: boolean
    /** Andere Anordnung der Zeichen (z. B. für kleine Leer-Zustände). */
    seed?: number
    /** Standbild (Einstellung „Animierter Hintergrund“ aus). */
    still?: boolean
  }>(),
  { mode: 'idle', progress: 0, anchor: null, fill: false, seed: 0x7e5, still: false },
)

const root = useTemplateRef<HTMLDivElement>('root')
const { reduced } = useMotion()

/** Mitte des Ankers relativ zur Szene (Prozent); ohne Anker rechts der Mitte. */
const focus = ref({ x: 72, y: 58 })

function measure() {
  const el = root.value
  const anchor = props.anchor
  if (!el || !anchor) return
  const box = el.getBoundingClientRect()
  const a = anchor.getBoundingClientRect()
  if (box.width < 1 || box.height < 1) return
  focus.value = {
    x: Math.min(100, Math.max(0, ((a.left + a.width / 2 - box.left) / box.width) * 100)),
    y: Math.min(100, Math.max(0, ((a.top + a.height / 2 - box.top) / box.height) * 100)),
  }
}

let resize: ResizeObserver | undefined
onMounted(() => {
  resize = new ResizeObserver(() => measure())
  if (root.value) resize.observe(root.value)
  if (props.anchor) resize.observe(props.anchor)
  measure()
})
watch(
  () => props.anchor,
  (anchor, before) => {
    if (before) resize?.unobserve(before)
    if (anchor) resize.observe(anchor)
    measure()
  },
)
onBeforeUnmount(() => resize?.disconnect())

/** Schwebende Prisma-X-Zeichen: stabile Anordnung je `seed` (Position in %, Größe in px, Bewegung). */
const marks = computed(() => {
  const random = rng(bannerSeed(`scene-${props.seed}`))
  const count = props.fill ? 6 : 5
  return Array.from({ length: count }, (_, i) => {
    const size = (props.fill ? 58 : 46) + random() * (props.fill ? 88 : 70)
    return {
      key: i,
      left: 8 + random() * 84,
      top: 10 + random() * 72,
      size,
      delay: -random() * 18,
      duration: 14 + random() * 10,
      opacity: 0.2 + random() * 0.2,
      violet: i % 2 === 1,
      drift: random() > 0.5 ? 1 : -1,
    }
  })
})

const animated = computed(() => !props.still && !reduced.value)
const charge = computed(() => (props.mode === 'starting' ? Math.min(100, Math.max(0, props.progress)) / 100 : props.mode === 'running' ? 1 : 0))
</script>

<template>
  <div
    ref="root"
    class="scene"
    :class="[`scene-${mode}`, { 'scene-fill': fill, 'scene-animated': animated }]"
    :style="{ '--fx': `${focus.x}%`, '--fy': `${focus.y}%`, '--charge': charge }"
    aria-hidden="true"
  >
    <div class="scene-base" />
    <div class="scene-aurora scene-aurora-cyan" />
    <div class="scene-aurora scene-aurora-violet" />
    <div class="scene-grid" />
    <div class="scene-sweep" />
    <svg
      v-for="m in marks"
      :key="m.key"
      class="scene-mark"
      :class="{ 'scene-mark-violet': m.violet }"
      viewBox="0 0 100 100"
      :style="{
        left: `${m.left}%`,
        top: `${m.top}%`,
        width: `${m.size}px`,
        height: `${m.size}px`,
        opacity: m.opacity,
        animationDelay: `${m.delay}s`,
        animationDuration: `${m.duration}s`,
        '--drift': m.drift,
      }"
    >
      <path class="mark-glow" d="M22 18 78 82 M78 18 22 82" />
      <path class="mark-beam-a" d="M22 18 78 82" />
      <path class="mark-beam-b" d="M78 18 22 82" />
      <path class="mark-core" d="M50 31 60 50 50 69 40 50Z" />
    </svg>
    <!-- Schleier für lesbaren Text: liegt über dem Grund, aber unter dem Schein. -->
    <slot />
    <div class="scene-glow" />
  </div>
</template>

<style scoped>
.scene {
  position: absolute;
  z-index: 0;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
  contain: strict;
  color: var(--color-primary-400);
}
.scene-base {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(75% 90% at 92% 5%, color-mix(in srgb, #27d9ff 24%, transparent), transparent 62%),
    radial-gradient(70% 85% at 8% 95%, color-mix(in srgb, #8b5cf6 26%, transparent), transparent 64%),
    radial-gradient(45% 50% at 62% 58%, color-mix(in srgb, #ff5bd8 11%, transparent), transparent 70%),
    linear-gradient(180deg, var(--color-base-900), var(--color-base-950));
}
/* Langsam wandernde Spektrum-Nebel (nur transform → günstig auf der GPU). */
.scene-aurora {
  position: absolute;
  width: 72%;
  aspect-ratio: 1;
  border-radius: 50%;
}
.scene-aurora-cyan {
  top: -30%;
  right: -12%;
  background: radial-gradient(closest-side, color-mix(in srgb, #27d9ff 38%, transparent), transparent 72%);
}
.scene-aurora-violet {
  bottom: -38%;
  left: -16%;
  background: radial-gradient(closest-side, color-mix(in srgb, #9465ff 40%, transparent), transparent 72%);
}
.scene-animated .scene-aurora-cyan {
  animation: aurora-cyan 16s ease-in-out infinite alternate;
}
.scene-animated .scene-aurora-violet {
  animation: aurora-violet 19s ease-in-out infinite alternate;
}
@keyframes aurora-cyan {
  from {
    transform: translate3d(-5%, -2%, 0) scale(1);
  }
  to {
    transform: translate3d(7%, 7%, 0) scale(1.12);
  }
}
@keyframes aurora-violet {
  from {
    transform: translate3d(4%, 4%, 0) scale(1.08);
  }
  to {
    transform: translate3d(-5%, -6%, 0) scale(0.96);
  }
}
/* Diagonales Lichtgitter: zwei gekreuzte Linienscharen unter ±45°, links zum Text hin ausgeblendet. */
.scene-grid {
  position: absolute;
  inset: 0;
  opacity: 0.65;
  background-image:
    linear-gradient(45deg, color-mix(in srgb, var(--color-primary-400) 11%, transparent) 1px, transparent 1px),
    linear-gradient(-45deg, color-mix(in srgb, var(--color-accent-violet-soft) 11%, transparent) 1px, transparent 1px);
  background-size: 48px 48px;
  -webkit-mask-image: radial-gradient(75% 95% at var(--fx) var(--fy), #000 10%, transparent 78%);
  mask-image: radial-gradient(75% 95% at var(--fx) var(--fy), #000 10%, transparent 78%);
}
.scene-fill .scene-grid {
  -webkit-mask-image: linear-gradient(180deg, #000, transparent 88%);
  mask-image: linear-gradient(180deg, #000, transparent 88%);
  opacity: 0.4;
}
/* Langsamer diagonaler Lichtstreifen. */
.scene-sweep {
  position: absolute;
  inset: -45%;
  background: linear-gradient(
    115deg,
    transparent 41%,
    color-mix(in srgb, #55d8ff 16%, transparent) 48%,
    color-mix(in srgb, #b79bff 18%, transparent) 52%,
    transparent 59%
  );
  opacity: 0.55;
  transform: translateX(-24%);
}
.scene-animated .scene-sweep {
  animation: sweep 18s linear infinite;
}
@keyframes sweep {
  from {
    transform: translateX(-38%);
  }
  to {
    transform: translateX(38%);
  }
}
.scene-mark {
  position: absolute;
  translate: -50% -50%;
  overflow: visible;
}
.scene-animated .scene-mark {
  animation-name: mark-drift;
  animation-timing-function: ease-in-out;
  animation-iteration-count: infinite;
}
@keyframes mark-drift {
  0%,
  100% {
    transform: translate3d(0, 0, 0) rotate(0deg);
  }
  50% {
    transform: translate3d(calc(var(--drift) * 6px), -12px, 0) rotate(calc(var(--drift) * 5deg));
  }
}
.mark-glow {
  fill: none;
  stroke: currentColor;
  stroke-width: 15;
  stroke-linecap: round;
  opacity: 0.22;
}
.mark-beam-a,
.mark-beam-b {
  fill: none;
  stroke-width: 5.5;
  stroke-linecap: round;
}
.mark-beam-a {
  stroke: var(--color-primary-300);
}
.mark-beam-b {
  stroke: var(--color-accent-violet-soft);
}
.scene-mark-violet .mark-beam-a {
  stroke: var(--color-accent-violet-soft);
}
.scene-mark-violet .mark-beam-b {
  stroke: var(--color-primary-300);
}
.mark-core {
  fill: #ffffff;
  opacity: 0.9;
}
/* Schein hinter dem Spielen-Knopf: wächst beim Start mit dem Fortschritt, hell, solange das Spiel läuft. */
.scene-glow {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(
      calc(28rem + var(--charge) * 10rem) calc(16rem + var(--charge) * 6rem) at var(--fx) var(--fy),
      color-mix(in srgb, var(--color-primary-500) calc(22% + var(--charge) * 14%), transparent),
      transparent 70%
    ),
    radial-gradient(
      calc(22rem + var(--charge) * 8rem) calc(13rem + var(--charge) * 5rem) at var(--fx) calc(var(--fy) + 8%),
      color-mix(in srgb, var(--color-accent-violet) 14%, transparent),
      transparent 72%
    );
  transition: background 0.4s ease;
}
.scene-fill .scene-glow {
  background:
    radial-gradient(60rem 30rem at 85% 0%, color-mix(in srgb, var(--color-primary-500) 12%, transparent), transparent 70%),
    radial-gradient(50rem 28rem at 0% 100%, color-mix(in srgb, var(--color-accent-violet) 12%, transparent), transparent 72%);
}
.scene-fill .scene-aurora {
  opacity: 0.55;
}
.scene-running .scene-glow {
  background: radial-gradient(40rem 22rem at var(--fx) var(--fy), color-mix(in srgb, var(--color-live-400) 34%, transparent), transparent 70%);
}
.scene-animated.scene-starting .scene-glow,
.scene-animated.scene-running .scene-glow {
  animation: glow-breathe 2.4s ease-in-out infinite;
}
@keyframes glow-breathe {
  50% {
    opacity: 0.72;
  }
}
/* Handy/Tablet quer: das Spektrum darf hier richtig leuchten. */
@media (orientation: landscape) and (max-height: 620px) {
  .scene-base {
    background:
      radial-gradient(80% 120% at 92% 0%, color-mix(in srgb, #27d9ff 36%, transparent), transparent 64%),
      radial-gradient(75% 115% at 4% 100%, color-mix(in srgb, #8b5cf6 38%, transparent), transparent 66%),
      radial-gradient(50% 70% at 60% 55%, color-mix(in srgb, #ff5bd8 16%, transparent), transparent 72%),
      linear-gradient(180deg, var(--color-base-900), var(--color-base-950));
  }
  .scene-aurora {
    width: 62%;
  }
  .scene-aurora-cyan {
    top: -46%;
    right: -2%;
  }
  .scene-aurora-violet {
    bottom: -56%;
    left: 2%;
  }
  .scene-grid {
    opacity: 0.8;
    background-size: 54px 54px;
  }
  .scene-sweep {
    opacity: 0.75;
  }
  .scene-fill .scene-grid {
    opacity: 0.55;
  }
}
:root[data-theme="light"] .scene-base {
  background:
    radial-gradient(75% 90% at 92% 5%, color-mix(in srgb, #27d9ff 20%, transparent), transparent 62%),
    radial-gradient(70% 85% at 8% 95%, color-mix(in srgb, #8b5cf6 18%, transparent), transparent 64%),
    linear-gradient(180deg, var(--color-base-900), var(--color-base-950));
}
:root[data-theme="light"] .scene-glow {
  opacity: 0.55;
}
</style>
