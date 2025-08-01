<template>
  <div class="min-h-screen bg-gradient-to-br from-primary-50 to-secondary-50">
    <!-- 顶部导航 -->
    <header class="bg-white/80 backdrop-blur-lg border-b border-gray-200/50 sticky top-0 z-40">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <div class="flex items-center space-x-4">
            <div class="flex items-center space-x-2">
              <div class="w-8 h-8 bg-instagram-gradient rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.99 1.99 0 013 12V7a4 4 0 014-4z" />
                </svg>
              </div>
              <h1 class="text-xl font-bold bg-gradient-to-r from-primary-600 to-secondary-600 bg-clip-text text-transparent">
                手语翻译
              </h1>
            </div>
          </div>
          
          <div class="flex items-center space-x-4">
            <!-- 连接状态 -->
            <div class="flex items-center space-x-2">
              <div :class="connectionStatusClasses"></div>
              <span class="text-sm font-medium text-gray-600">
                {{ connectionStatusText }}
              </span>
              <!-- 连接状态详情按钮 -->
              <button
                v-if="translation.connectionState.value !== 'connected'"
                @click="showConnectionInfo = true"
                class="text-xs text-gray-400 hover:text-gray-600 ml-2"
                title="查看连接详情"
              >
                ℹ️
              </button>
            </div>
            
            <!-- 设置按钮 -->
            <IconButton variant="secondary" @click="showSettings = true">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
            </IconButton>
          </div>
        </div>
      </div>
    </header>

    <!-- 主要内容区域 -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        <!-- 视频区域 -->
        <div class="lg:col-span-2">
          <BaseCard class="overflow-hidden">
            <div class="aspect-video bg-gray-900 rounded-xl relative overflow-hidden">
              <!-- 视频元素 -->
              <video
                ref="videoRef"
                :srcObject="webrtc.stream.value"
                autoplay
                muted
                playsinline
                class="w-full h-full object-cover"
                @loadedmetadata="onVideoReady"
              />
              
              <!-- 视频覆盖层 -->
              <div class="absolute inset-0 pointer-events-none">
                <!-- 录制指示器 -->
                <div v-if="isRecording" class="absolute top-4 left-4 flex items-center space-x-2">
                  <div class="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
                  <span class="text-white text-sm font-medium">录制中</span>
                </div>
                
                <!-- 帧率显示 -->
                <div class="absolute top-4 right-4 bg-black/50 rounded-lg px-3 py-1">
                  <span class="text-white text-sm">{{ videoStats.fps }} FPS</span>
                </div>
                
                <!-- 缓冲区状态 -->
                <div class="absolute bottom-4 left-4 right-4">
                  <div class="bg-black/50 rounded-lg p-3">
                    <div class="flex items-center justify-between mb-2">
                      <span class="text-white text-sm">帧缓冲区</span>
                      <span class="text-white text-sm">{{ bufferProgress }}%</span>
                    </div>
                    <div class="w-full bg-gray-700 rounded-full h-2">
                      <div 
                        class="bg-instagram-gradient h-2 rounded-full transition-all duration-300"
                        :style="{ width: `${bufferProgress}%` }"
                      ></div>
                    </div>
                  </div>
                </div>
              </div>
              
              <!-- 加载状态 -->
              <div v-if="!webrtc.isActive.value" class="absolute inset-0 flex items-center justify-center bg-gray-900">
                <div class="text-center">
                  <LoadingSpinner v-if="webrtc.stream.value === null" type="instagram" size="lg" color="white" />
                  <div v-else class="space-y-4">
                    <svg class="mx-auto w-16 h-16 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    <p class="text-gray-400">点击开始使用摄像头</p>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 控制按钮 -->
            <div class="p-6 bg-white border-t border-gray-100">
              <div class="flex items-center justify-center space-x-4">
                <BaseButton
                  v-if="!webrtc.isActive.value"
                  variant="primary"
                  size="lg"
                  :loading="webrtc.stream.value !== null && !webrtc.isActive.value"
                  @click="startTranslation"
                >
                  <svg class="w-6 h-6 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.828 14.828a4 4 0 01-5.656 0M9 10h1m4 0h1m-6 4h1m4 0h1m-6-8h8a2 2 0 012 2v8a2 2 0 01-2 2H8a2 2 0 01-2-2V8a2 2 0 012-2z" />
                  </svg>
                  开始翻译
                </BaseButton>
                
                <template v-else>
                  <BaseButton
                    v-if="!isRecording"
                    variant="primary"
                    size="lg"
                    @click="startRecording"
                  >
                    <svg class="w-6 h-6 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    开始录制
                  </BaseButton>
                  
                  <BaseButton
                    v-else
                    variant="danger"
                    size="lg"
                    @click="stopRecording"
                  >
                    <svg class="w-6 h-6 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 10h6v4H9V10z" />
                    </svg>
                    停止录制
                  </BaseButton>
                  
                  <IconButton variant="secondary" @click="webrtc.switchCamera">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                    </svg>
                  </IconButton>
                  
                  <IconButton variant="danger" @click="stopTranslation">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </IconButton>
                </template>
              </div>
              
              <!-- 错误提示 -->
              <div v-if="webrtc.error.value || translation.error.value" class="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
                <p class="text-red-600 text-sm">
                  {{ webrtc.error.value || translation.error.value }}
                </p>
              </div>
            </div>
          </BaseCard>
        </div>

        <!-- 翻译结果区域 -->
        <div class="space-y-6">
          <!-- 当前翻译结果 -->
          <BaseCard>
            <div class="p-6">
              <h3 class="text-lg font-semibold text-gray-900 mb-4">翻译结果</h3>
              
              <div v-if="translation.isTranslating.value" class="text-center py-8">
                <LoadingSpinner type="instagram" size="lg" text="正在翻译..." />
              </div>
              
              <div v-else-if="currentTranslation" class="space-y-4">
                <div class="bg-gradient-to-r from-primary-50 to-secondary-50 rounded-xl p-4">
                  <p class="text-lg font-medium text-gray-900 leading-relaxed">
                    {{ currentTranslation.text }}
                  </p>
                </div>
                
                <div class="flex items-center justify-between text-sm text-gray-500">
                  <span>置信度: {{ (currentTranslation.confidence * 100).toFixed(1) }}%</span>
                  <span>{{ formatTime(currentTranslation.timestamp) }}</span>
                </div>
                
                <!-- 替代翻译 -->
                <div v-if="currentTranslation.alternatives && currentTranslation.alternatives.length > 0" class="space-y-2">
                  <h4 class="text-sm font-medium text-gray-700">其他可能的翻译:</h4>
                  <div class="space-y-1">
                    <div
                      v-for="alt in currentTranslation.alternatives"
                      :key="alt.text"
                      class="text-sm text-gray-600 bg-gray-50 rounded-lg px-3 py-2"
                    >
                      {{ alt.text }} ({{ (alt.confidence * 100).toFixed(1) }}%)
                    </div>
                  </div>
                </div>
              </div>
              
              <div v-else class="text-center py-8 text-gray-500">
                <svg class="mx-auto w-12 h-12 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
                <p>开始录制手语动作来获取翻译</p>
              </div>
            </div>
          </BaseCard>

          <!-- 翻译历史 -->
          <BaseCard>
            <div class="p-6">
              <div class="flex items-center justify-between mb-4">
                <h3 class="text-lg font-semibold text-gray-900">翻译历史</h3>
                <button
                  v-if="translation.translations.value.length > 0"
                  @click="translation.clearTranslations"
                  class="text-sm text-gray-500 hover:text-gray-700"
                >
                  清空
                </button>
              </div>
              
              <div v-if="translation.translations.value.length === 0" class="text-center py-8 text-gray-500">
                <p class="text-sm">暂无翻译历史</p>
              </div>
              
              <div v-else class="space-y-3 max-h-96 overflow-y-auto">
                <div
                  v-for="result in translation.translations.value.slice(0, 10)"
                  :key="result.id"
                  class="bg-gray-50 rounded-lg p-3 hover:bg-gray-100 transition-colors cursor-pointer"
                  @click="selectTranslation(result)"
                >
                  <p class="text-sm font-medium text-gray-900 mb-1">
                    {{ result.text }}
                  </p>
                  <div class="flex items-center justify-between text-xs text-gray-500">
                    <span>{{ (result.confidence * 100).toFixed(1) }}%</span>
                    <span>{{ formatTime(result.timestamp) }}</span>
                  </div>
                </div>
              </div>
            </div>
          </BaseCard>

          <!-- 统计信息 -->
          <BaseCard>
            <div class="p-6">
              <h3 class="text-lg font-semibold text-gray-900 mb-4">统计信息</h3>
              
              <div class="grid grid-cols-2 gap-4">
                <div class="text-center">
                  <div class="text-2xl font-bold text-primary-600">{{ translationStats.totalTranslations }}</div>
                  <div class="text-sm text-gray-500">总翻译次数</div>
                </div>
                
                <div class="text-center">
                  <div class="text-2xl font-bold text-success-600">{{ translationStats.successRate }}%</div>
                  <div class="text-sm text-gray-500">成功率</div>
                </div>
                
                <div class="text-center">
                  <div class="text-2xl font-bold text-secondary-600">{{ translationStats.averageLatency.toFixed(0) }}ms</div>
                  <div class="text-sm text-gray-500">平均延迟</div>
                </div>
                
                <div class="text-center">
                  <div class="text-2xl font-bold text-gray-600">{{ videoStats.fps }}</div>
                  <div class="text-sm text-gray-500">视频帧率</div>
                </div>
              </div>
            </div>
          </BaseCard>
        </div>
      </div>
    </main>

    <!-- 设置模态框 -->
    <BaseModal v-model="showSettings" size="lg">
      <template #header>
        <h3 class="text-lg font-semibold text-gray-900">翻译设置</h3>
      </template>
      
      <div class="space-y-6">
        <!-- WebSocket设置 -->
        <div>
          <h4 class="text-sm font-medium text-gray-900 mb-3">连接设置</h4>
          <div class="space-y-3">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">API地址</label>
              <input
                v-model="translation.config.apiUrl"
                type="text"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="ws://localhost:8080/translate"
              />
            </div>
            
            <div class="grid grid-cols-2 gap-3">
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">重连次数</label>
                <input
                  v-model.number="translation.config.reconnectAttempts"
                  type="number"
                  min="1"
                  max="10"
                  class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              </div>
              
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">重连延迟(ms)</label>
                <input
                  v-model.number="translation.config.reconnectDelay"
                  type="number"
                  min="500"
                  max="10000"
                  step="500"
                  class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              </div>
            </div>
          </div>
        </div>
        
        <!-- 视频设置 -->
        <div>
          <h4 class="text-sm font-medium text-gray-900 mb-3">视频设置</h4>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">分辨率宽度</label>
              <input
                v-model.number="webrtc.videoConfig.width"
                type="number"
                min="320"
                max="1920"
                step="160"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
            
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">分辨率高度</label>
              <input
                v-model.number="webrtc.videoConfig.height"
                type="number"
                min="240"
                max="1080"
                step="120"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
            
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">帧率(FPS)</label>
              <input
                v-model.number="webrtc.videoConfig.fps"
                type="number"
                min="15"
                max="60"
                step="15"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
            
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">摄像头方向</label>
              <select
                v-model="webrtc.videoConfig.facingMode"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="user">前置摄像头</option>
                <option value="environment">后置摄像头</option>
              </select>
            </div>
          </div>
        </div>
      </div>
      
      <template #footer>
        <div class="flex justify-end space-x-3">
          <BaseButton variant="secondary" @click="showSettings = false">
            取消
          </BaseButton>
          <BaseButton variant="primary" @click="applySettings">
            应用设置
          </BaseButton>
        </div>
      </template>
    </BaseModal>

    <!-- 连接信息模态框 -->
    <BaseModal v-model="showConnectionInfo" size="md">
      <template #header>
        <h3 class="text-lg font-semibold text-gray-900">连接状态详情</h3>
      </template>
      
      <div class="space-y-4">
        <div class="bg-gray-50 rounded-lg p-4">
          <h4 class="font-medium text-gray-900 mb-3">当前状态</h4>
          <div class="space-y-2 text-sm">
            <div class="flex justify-between">
              <span class="text-gray-600">连接状态:</span>
              <span :class="translation.connectionState.value === 'connected' ? 'text-green-600' : 'text-red-600'">
                {{ connectionStatusText }}
              </span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-600">服务器地址:</span>
              <span class="text-gray-900 font-mono text-xs">{{ translation.config.apiUrl }}</span>
            </div>
            <div v-if="translation.error.value" class="flex justify-between">
              <span class="text-gray-600">错误信息:</span>
              <span class="text-red-600 text-xs">{{ translation.error.value }}</span>
            </div>
          </div>
        </div>

        <div v-if="translation.connectionState.value !== 'connected'" class="bg-blue-50 rounded-lg p-4">
          <h4 class="font-medium text-blue-900 mb-3">🔧 解决方案</h4>
          <div class="text-sm text-blue-800 space-y-2">
            <p><strong>1. 启动I3D API服务器:</strong></p>
            <div class="bg-blue-100 rounded p-2 font-mono text-xs">
              cd backend && python start_server.py
            </div>
            
            <p><strong>2. 检查依赖安装:</strong></p>
            <div class="bg-blue-100 rounded p-2 font-mono text-xs">
              pip install -r backend/requirements.txt
            </div>
            
            <p><strong>3. 检查服务器状态:</strong></p>
            <div class="bg-blue-100 rounded p-2 font-mono text-xs">
              curl http://localhost:8080/health
            </div>
          </div>
        </div>

      </div>
      
      <template #footer>
        <div class="flex justify-between">
          <button
            @click="retryConnection"
            :disabled="translation.connectionState.value === 'connecting'"
            class="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {{ translation.connectionState.value === 'connecting' ? '连接中...' : '重试连接' }}
          </button>
          <BaseButton variant="secondary" @click="showConnectionInfo = false">
            关闭
          </BaseButton>
        </div>
      </template>
    </BaseModal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useWebRTC } from '@/composables/useWebRTC'
import { useVideoProcessor } from '@/composables/useVideoProcessor'
import { useTranslation } from '@/composables/useTranslation'
import BaseButton from '@/components/BaseButton.vue'
import BaseCard from '@/components/BaseCard.vue'
import BaseModal from '@/components/BaseModal.vue'
import IconButton from '@/components/IconButton.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import type { TranslationResult } from '@/types'

// 组合式函数
const webrtc = useWebRTC()
const videoProcessor = useVideoProcessor()
const translation = useTranslation()

// 响应式数据
const videoRef = ref<HTMLVideoElement>()
const showSettings = ref(false)
const showConnectionInfo = ref(false)
const isRecording = ref(false)
const processingInterval = ref<NodeJS.Timeout>()

// 计算属性
const currentTranslation = computed(() => translation.getLatestTranslation())

const translationStats = computed(() => translation.getStats())

const videoStats = computed(() => videoProcessor.getStats())

const bufferProgress = computed(() => {
  const stats = videoProcessor.getStats()
  return Math.round(stats.bufferFilled || 0)
})

const connectionStatusClasses = computed(() => {
  const baseClasses = 'w-2 h-2 rounded-full'
  switch (translation.connectionState.value) {
    case 'connected':
      return `${baseClasses} bg-green-500`
    case 'connecting':
      return `${baseClasses} bg-yellow-500 animate-pulse`
    case 'error':
      return `${baseClasses} bg-red-500`
    default:
      return `${baseClasses} bg-gray-400`
  }
})

const connectionStatusText = computed(() => {
  switch (translation.connectionState.value) {
    case 'connected':
      return '已连接'
    case 'connecting':
      return '连接中...'
    case 'error':
      return '连接错误'
    default:
      return '未连接'
  }
})

// 方法
const formatTime = (timestamp: number): string => {
  return new Date(timestamp).toLocaleTimeString('zh-CN', {
    hour12: false,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  })
}

const onVideoReady = () => {
  console.log('视频准备就绪')
}

const startTranslation = async () => {
  try {
    // 启动摄像头
    const success = await webrtc.startCamera()
    if (!success) {
      return
    }
    
    // 连接翻译服务
    await translation.connect()
    
  } catch (error) {
    console.error('启动翻译失败:', error)
  }
}

const stopTranslation = () => {
  stopRecording()
  webrtc.stopCamera()
  translation.disconnect()
}

const startRecording = () => {
  if (!videoRef.value || !webrtc.isActive.value) {
    return
  }
  
  isRecording.value = true
  videoProcessor.clearBuffer()
  
  // 开始定期处理视频帧
  processingInterval.value = setInterval(() => {
    if (videoRef.value && isRecording.value) {
      const result = videoProcessor.processFrameForTransmission(videoRef.value)
      
      if (result && translation.isConnected.value && !translation.isTranslating.value) {
        // 发送翻译请求
        translation.translateFrameSequence(result.sequenceData, result)
      }
    }
  }, 1000 / 30) // 30 FPS处理频率
}

const stopRecording = () => {
  isRecording.value = false
  
  if (processingInterval.value) {
    clearInterval(processingInterval.value)
    processingInterval.value = undefined
  }
  
  videoProcessor.clearBuffer()
}

const selectTranslation = (result: TranslationResult) => {
  // 可以在这里添加选择翻译结果的逻辑
  console.log('选择翻译结果:', result)
}

const applySettings = async () => {
  showSettings.value = false
  
  // 如果摄像头正在运行，重新启动以应用新设置
  if (webrtc.isActive.value) {
    await webrtc.updateConfig(webrtc.videoConfig)
  }
  
  // 如果翻译服务已连接，重新连接以应用新设置
  if (translation.isConnected.value) {
    translation.disconnect()
    await new Promise(resolve => setTimeout(resolve, 1000))
    await translation.connect()
  }
}

const retryConnection = async () => {
  await translation.retry()
}


// 生命周期
onMounted(() => {
  // 页面加载完成后可以做一些初始化工作
  console.log('翻译界面已加载')
})

onUnmounted(() => {
  // 清理资源
  stopRecording()
  webrtc.stopCamera()
  translation.disconnect()
})
</script>

<style scoped>
/* 动画延迟类 */
.animate-delay-100 {
  animation-delay: 100ms;
}

.animate-delay-200 {
  animation-delay: 200ms;
}

.animate-delay-300 {
  animation-delay: 300ms;
}
</style>