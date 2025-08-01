<template>
  <div :class="containerClasses">
    <div v-if="type === 'spinner'" :class="spinnerClasses"></div>
    
    <div v-else-if="type === 'dots'" class="flex space-x-1">
      <div
        v-for="i in 3"
        :key="i"
        :class="[dotClasses, `animate-delay-${i * 100}`]"
      ></div>
    </div>
    
    <div v-else-if="type === 'pulse'" :class="pulseClasses"></div>
    
    <div v-else-if="type === 'instagram'" class="relative">
      <div class="w-8 h-8 border-4 border-gray-200 rounded-full"></div>
      <div class="absolute inset-0 w-8 h-8 border-4 border-transparent border-t-primary-600 rounded-full animate-spin"></div>
      <div class="absolute inset-1 w-6 h-6 border-4 border-transparent border-t-primary-400 rounded-full animate-spin" style="animation-direction: reverse; animation-duration: 0.8s;"></div>
    </div>
    
    <!-- 加载文字 -->
    <p v-if="text" :class="textClasses">{{ text }}</p>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  type?: 'spinner' | 'dots' | 'pulse' | 'instagram'
  size?: 'sm' | 'md' | 'lg' | 'xl'
  color?: 'primary' | 'secondary' | 'white' | 'gray'
  text?: string
  center?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  type: 'spinner',
  size: 'md',
  color: 'primary',
  center: false,
})

const containerClasses = computed(() => {
  const baseClasses = ['flex flex-col items-center']
  
  if (props.center) {
    baseClasses.push('justify-center min-h-[200px]')
  }
  
  return baseClasses.join(' ')
})

const spinnerClasses = computed(() => {
  const baseClasses = ['border-4 rounded-full animate-spin']
  
  // 尺寸
  const sizeClasses = {
    sm: 'w-4 h-4 border-2',
    md: 'w-8 h-8 border-4',
    lg: 'w-12 h-12 border-4',
    xl: 'w-16 h-16 border-4',
  }
  
  // 颜色
  const colorClasses = {
    primary: 'border-gray-200 border-t-primary-600',
    secondary: 'border-gray-200 border-t-secondary-600',
    white: 'border-gray-300 border-t-white',
    gray: 'border-gray-300 border-t-gray-600',
  }
  
  return [
    ...baseClasses,
    sizeClasses[props.size],
    colorClasses[props.color],
  ].join(' ')
})

const dotClasses = computed(() => {
  const baseClasses = ['rounded-full animate-bounce']
  
  // 尺寸
  const sizeClasses = {
    sm: 'w-1 h-1',
    md: 'w-2 h-2',
    lg: 'w-3 h-3',
    xl: 'w-4 h-4',
  }
  
  // 颜色
  const colorClasses = {
    primary: 'bg-primary-600',
    secondary: 'bg-secondary-600',
    white: 'bg-white',
    gray: 'bg-gray-600',
  }
  
  return [
    ...baseClasses,
    sizeClasses[props.size],
    colorClasses[props.color],
  ].join(' ')
})

const pulseClasses = computed(() => {
  const baseClasses = ['rounded-full animate-pulse']
  
  // 尺寸
  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12',
    xl: 'w-16 h-16',
  }
  
  // 颜色
  const colorClasses = {
    primary: 'bg-primary-600',
    secondary: 'bg-secondary-600',
    white: 'bg-white',
    gray: 'bg-gray-600',
  }
  
  return [
    ...baseClasses,
    sizeClasses[props.size],
    colorClasses[props.color],
  ].join(' ')
})

const textClasses = computed(() => {
  const baseClasses = ['mt-2 text-sm font-medium']
  
  // 颜色
  const colorClasses = {
    primary: 'text-primary-600',
    secondary: 'text-secondary-600',
    white: 'text-white',
    gray: 'text-gray-600',
  }
  
  return [
    ...baseClasses,
    colorClasses[props.color],
  ].join(' ')
})
</script>