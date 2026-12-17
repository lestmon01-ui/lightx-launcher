<script setup lang="ts">
// Small prism-X mark – the LightX logo as a compact glyph. Used sparingly: before page and section
// titles, in empty states and dialog headers. `outline` = strokes only (quieter).
withDefaults(defineProps<{ size?: number; outline?: boolean }>(), { size: 14, outline: false })
</script>

<template>
  <svg :width="size" :height="size" viewBox="0 0 24 24" class="cube-mark shrink-0" aria-hidden="true" focusable="false">
    <template v-if="outline">
      <path d="M5 4.5 19 19.5 M19 4.5 5 19.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" />
      <path d="M12 8.2 13.8 12 12 15.8 10.2 12Z" fill="currentColor" />
    </template>
    <template v-else>
      <path class="beam-a" d="M5 4.5 19 19.5" fill="none" stroke-width="2.7" stroke-linecap="round" />
      <path class="beam-b" d="M19 4.5 5 19.5" fill="none" stroke-width="2.7" stroke-linecap="round" />
      <path class="core" d="M12 7.4 14.2 12 12 16.6 9.8 12Z" />
    </template>
  </svg>
</template>

<style scoped>
.cube-mark {
  color: var(--color-primary-400);
}
.beam-a {
  stroke: var(--color-primary-300);
}
.beam-b {
  stroke: var(--color-accent-violet-soft);
}
.core {
  fill: #ffffff;
}
</style>
