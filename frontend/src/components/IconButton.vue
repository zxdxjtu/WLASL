<template>
  <button
    :class="buttonClasses"
    :disabled="disabled"
    @click="$emit('click', $event)"
  >
    <slot />
  </button>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  variant?: 'primary' | 'secondary' | 'danger' | 'success' | 'warning'
  size?: 'sm' | 'md' | 'lg' | 'xl'
  disabled?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  variant: 'secondary',
  size: 'md',
  disabled: false,
})

defineEmits<{
  click: [event: Event]
}>()

const buttonClasses = computed(() => {
  const baseClasses = [
    'inline-flex items-center justify-center rounded-full transition-all duration-300 focus:outline-none focus:ring-4 hover:scale-110 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed',
  ]

  // 变体样式
  const variantClasses = {
    primary: 'text-white bg-instagram-gradient hover:shadow-instagram focus:ring-primary-500/20',
    secondary: 'text-gray-600 bg-white hover:bg-primary-600 hover:text-white shadow-card focus:ring-gray-500/20',
    danger: 'text-white bg-error-500 hover:bg-error-600 focus:ring-error-500/20',
    success: 'text-white bg-success-500 hover:bg-success-600 focus:ring-success-500/20',
    warning: 'text-white bg-warning-500 hover:bg-warning-600 focus:ring-warning-500/20',
  }

  // 尺寸样式
  const sizeClasses = {
    sm: 'w-8 h-8 text-sm',
    md: 'w-12 h-12 text-base',
    lg: 'w-16 h-16 text-lg',
    xl: 'w-20 h-20 text-xl',
  }

  return [
    ...baseClasses,
    variantClasses[props.variant],
    sizeClasses[props.size],
  ].join(' ')
})
</script>