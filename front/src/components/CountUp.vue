<template>
  <span class="count-up">{{ prefix }}{{ display }}{{ suffix }}</span>
</template>

<script setup>
import { ref, watch, onUnmounted } from 'vue'

const props = defineProps({
  value: { type: [Number, String], default: 0 },
  decimals: { type: Number, default: 0 },
  prefix: { type: String, default: '' },
  suffix: { type: String, default: '' },
  duration: { type: Number, default: 900 }
})

const toNum = (v) => {
  const n = Number(typeof v === 'string' ? v.replace(/[^\d.\-]/g, '') : v)
  return Number.isFinite(n) ? n : 0
}

// 千分位 + 小数位
const format = (n) => {
  const fixed = n.toFixed(props.decimals)
  const [int, dec] = fixed.split('.')
  const intFmt = Number(int).toLocaleString('en-US')
  return dec ? `${intFmt}.${dec}` : intFmt
}

const display = ref(format(toNum(props.value)))
let raf = null

const animate = (from, to) => {
  if (raf) cancelAnimationFrame(raf)
  const start = performance.now()
  const ease = (t) => 1 - Math.pow(1 - t, 3)
  const tick = (now) => {
    const p = Math.min((now - start) / props.duration, 1)
    display.value = format(from + (to - from) * ease(p))
    if (p < 1) raf = requestAnimationFrame(tick)
  }
  raf = requestAnimationFrame(tick)
}

watch(() => toNum(props.value), (nv, ov) => {
  animate(toNum(ov), nv)
}, { immediate: true })

onUnmounted(() => { if (raf) cancelAnimationFrame(raf) })
</script>

<style scoped>
.count-up { font-variant-numeric: tabular-nums; }
</style>
