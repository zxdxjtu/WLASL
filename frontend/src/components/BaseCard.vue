<template>
  <div :class="cardClasses" @click="handleClick">
    <!-- 卡片头部 -->
    <div v-if="$slots.header" class="card-header p-6 border-b border-gray-100">
      <slot name="header" />
    </div>

    <!-- 卡片内容 -->
    <div :class="bodyClasses">
      <slot />
    </div>

    <!-- 卡片底部 -->
    <div v-if="$slots.footer" class="card-footer p-6 bg-gray-50 border-t border-gray-100">
      <slot name="footer" />
    </div>

    <!-- 渐变覆盖层（仅渐变卡片） -->
    <div v-if="gradient && !noOverlay" class="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent pointer-events-none rounded-2xl"></div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  variant?: 'default' | 'gradient' | 'bordered' | 'shadow'
  padding?: boolean
  hover?: boolean
  clickable?: boolean
  gradient?: boolean
  noOverlay?: boolean
  rounded?: 'sm' | 'md' | 'lg' | 'xl'
}

const props = withDefaults(defineProps<Props>(), {
  variant: 'default',
  padding: true,
  hover: true,
  clickable: false,
  gradient: false,
  noOverlay: false,
  rounded: 'lg',
})

const emit = defineEmits<{
  click: [event: Event]
}>()

const cardClasses = computed(() => {
  const baseClasses = [
    'bg-white rounded-2xl transition-all duration-300 relative overflow-hidden',
  ]

  // 变体样式
  const variantClasses = {
    default: 'shadow-card',
    gradient: 'bg-instagram-gradient text-white shadow-instagram',
    bordered: 'border-2 border-gray-200 shadow-sm',
    shadow: 'shadow-card-hover',
  }

  // 圆角大小
  const roundedClasses = {
    sm: 'rounded-lg',
    md: 'rounded-xl',
    lg: 'rounded-2xl',
    xl: 'rounded-3xl',
  }

  return [
    ...baseClasses,
    variantClasses[props.variant],
    roundedClasses[props.rounded],
    props.hover ? 'hover:shadow-card-hover hover:-translate-y-1' : '',
    props.clickable ? 'cursor-pointer' : '',
  ].filter(Boolean).join(' ')
})

const bodyClasses = computed(() => {
  return [
    props.padding ? 'p-6' : '',
  ].filter(Boolean).join(' ')
})

const handleClick = (event: Event) => {
  if (props.clickable) {
    emit('click', event)
  }
}
</script>

<style scoped>
.card-header:last-child {
  @apply border-b-0;
}

.card-footer:last-child {
  @apply border-t-0 bg-transparent;
}
</style>