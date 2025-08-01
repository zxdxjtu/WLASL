<template>
  <component
    :is="tag"
    :class="buttonClasses"
    :disabled="disabled || loading"
    @click="handleClick"
  >
    <!-- 加载状态 -->
    <div v-if="loading" class="flex items-center">
      <div class="spinner mr-2"></div>
      <span v-if="loadingText">{{ loadingText }}</span>
      <span v-else><slot /></span>
    </div>
    
    <!-- 正常状态 -->
    <template v-else>
      <!-- 左侧图标 -->
      <span v-if="$slots.icon" class="mr-2">
        <slot name="icon" />
      </span>
      
      <!-- 按钮文字 -->
      <slot />
      
      <!-- 右侧图标 -->
      <span v-if="$slots.iconRight" class="ml-2">
        <slot name="iconRight" />
      </span>
    </template>
  </component>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger'
  size?: 'sm' | 'md' | 'lg' | 'xl'
  tag?: 'button' | 'a' | 'router-link'
  disabled?: boolean
  loading?: boolean
  loadingText?: string
  fullWidth?: boolean
  rounded?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  variant: 'primary',
  size: 'md',
  tag: 'button',
  disabled: false,
  loading: false,
  fullWidth: false,
  rounded: false,
})

const emit = defineEmits<{
  click: [event: Event]
}>()

const buttonClasses = computed(() => {
  const baseClasses = [
    'inline-flex items-center justify-center font-semibold transition-all duration-300 focus:outline-none focus:ring-4 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed',
  ]

  // 变体样式
  const variantClasses = {
    primary: 'text-white bg-instagram-gradient hover:shadow-instagram hover:scale-105 focus:ring-primary-500/20',
    secondary: 'text-primary-600 bg-white border-2 border-primary-600 hover:bg-primary-600 hover:text-white hover:scale-105 focus:ring-primary-500/20',
    outline: 'text-gray-700 bg-transparent border-2 border-gray-300 hover:bg-gray-50 hover:border-gray-400 focus:ring-gray-500/20',
    ghost: 'text-gray-700 bg-transparent hover:bg-gray-100 focus:ring-gray-500/20',
    danger: 'text-white bg-error-500 hover:bg-error-600 hover:scale-105 focus:ring-error-500/20',
  }

  // 尺寸样式
  const sizeClasses = {
    sm: 'px-3 py-2 text-sm',
    md: 'px-6 py-3 text-base',
    lg: 'px-8 py-4 text-lg',
    xl: 'px-10 py-5 text-xl',
  }

  // 圆角样式
  const roundedClasses = props.rounded ? 'rounded-full' : 'rounded-xl'

  return [
    ...baseClasses,
    variantClasses[props.variant],
    sizeClasses[props.size],
    roundedClasses,
    props.fullWidth ? 'w-full' : '',
  ].filter(Boolean).join(' ')
})

const handleClick = (event: Event) => {
  if (!props.disabled && !props.loading) {
    emit('click', event)
  }
}
</script>