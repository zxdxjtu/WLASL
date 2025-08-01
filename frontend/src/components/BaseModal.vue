<template>
  <Teleport to="body">
    <Transition name="modal">
      <div
        v-if="modelValue"
        class="fixed inset-0 z-50 flex items-center justify-center p-4"
        @click="handleBackdropClick"
      >
        <!-- 遮罩层 -->
        <div class="absolute inset-0 bg-black/50 backdrop-blur-sm"></div>
        
        <!-- 模态框内容 -->
        <div
          ref="modalRef"
          :class="modalClasses"
          @click.stop
        >
          <!-- 关闭按钮 -->
          <button
            v-if="showClose"
            class="absolute top-4 right-4 p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-full transition-colors"
            @click="close"
          >
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>

          <!-- 模态框头部 -->
          <div v-if="$slots.header" class="px-6 py-4 border-b border-gray-100">
            <slot name="header" />
          </div>

          <!-- 模态框内容 -->
          <div :class="bodyClasses">
            <slot />
          </div>

          <!-- 模态框底部 -->
          <div v-if="$slots.footer" class="px-6 py-4 bg-gray-50 border-t border-gray-100 rounded-b-2xl">
            <slot name="footer" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { computed, ref, watch, nextTick } from 'vue'

interface Props {
  modelValue: boolean
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'full'
  showClose?: boolean
  closeOnBackdrop?: boolean
  persistent?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  size: 'md',
  showClose: true,
  closeOnBackdrop: true,
  persistent: false,
})

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
  close: []
  open: []
}>()

const modalRef = ref<HTMLElement>()

const modalClasses = computed(() => {
  const baseClasses = [
    'relative bg-white rounded-2xl shadow-card-hover max-h-[90vh] overflow-y-auto animate-scale-in',
  ]

  const sizeClasses = {
    sm: 'w-full max-w-md',
    md: 'w-full max-w-lg',
    lg: 'w-full max-w-2xl',
    xl: 'w-full max-w-4xl',
    full: 'w-full h-full max-w-none max-h-none rounded-none',
  }

  return [
    ...baseClasses,
    sizeClasses[props.size],
  ].join(' ')
})

const bodyClasses = computed(() => {
  return [
    'p-6',
    props.size === 'full' ? 'flex-1 overflow-y-auto' : '',
  ].filter(Boolean).join(' ')
})

const close = () => {
  if (!props.persistent) {
    emit('update:modelValue', false)
    emit('close')
  }
}

const handleBackdropClick = () => {
  if (props.closeOnBackdrop) {
    close()
  }
}

// 键盘事件处理
const handleKeydown = (event: KeyboardEvent) => {
  if (event.key === 'Escape' && props.modelValue) {
    close()
  }
}

// 焦点管理
const focusModal = async () => {
  await nextTick()
  modalRef.value?.focus()
}

watch(
  () => props.modelValue,
  (newValue) => {
    if (newValue) {
      document.addEventListener('keydown', handleKeydown)
      document.body.style.overflow = 'hidden'
      focusModal()
      emit('open')
    } else {
      document.removeEventListener('keydown', handleKeydown)
      document.body.style.overflow = ''
    }
  },
  { immediate: true }
)
</script>

<style scoped>
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .animate-scale-in,
.modal-leave-active .animate-scale-in {
  transition: transform 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.modal-enter-from .animate-scale-in,
.modal-leave-to .animate-scale-in {
  transform: scale(0.8);
}
</style>