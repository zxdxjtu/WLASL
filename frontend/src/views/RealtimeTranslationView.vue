<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 to-purple-50">
    <!-- 顶部导航 -->
    <header class="bg-white/80 backdrop-blur-lg border-b border-gray-200/50 sticky top-0 z-40">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <div class="flex items-center space-x-4">
            <div class="flex items-center space-x-2">
              <div class="w-8 h-8 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center">
                <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <h1 class="text-xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
                实时手语识别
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
              <span v-if="performanceStats.fps > 0" class="text-xs text-gray-500">
                {{ performanceStats.fps.toFixed(1) }}fps
              </span>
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
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 h-[calc(100vh-12rem)]">
        
        <!-- 左侧：视频区域 -->
        <div class="flex flex-col">
          <BaseCard class="flex-1 overflow-hidden">
            <div class="h-full bg-gray-900 rounded-xl relative overflow-hidden">
              <!-- 视频元素 -->
              <video
                ref="videoRef"
                autoplay
                muted
                playsinline
                class="w-full h-full object-cover"
                @loadedmetadata="onVideoReady"
              />
              
              <!-- Canvas for frame capture -->
              <canvas
                ref="canvasRef"
                class="absolute inset-0 invisible"
                width="224"
                height="224"
              />
              
              <!-- 视频覆盖层 -->
              <div class="absolute inset-0 pointer-events-none">
                <!-- 实时识别指示器 -->
                <div v-if="isRealTimeActive" class="absolute top-4 left-4 space-y-2">
                  <div class="flex items-center space-x-2">
                    <div class="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
                    <span class="text-white text-sm font-medium">实时识别中</span>
                  </div>
                  
                  <!-- 视频录制指示器 -->
                  <div v-if="videoRecordingStats.recording_enabled && videoRecordingStats.current_recording" 
                       class="flex items-center space-x-2">
                    <div class="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
                    <span class="text-white text-sm font-medium">录制中</span>
                  </div>
                </div>
                
                <!-- 性能指标 -->
                <div class="absolute top-4 right-4 space-y-1">
                  <div class="bg-black/50 backdrop-blur-sm rounded-lg px-3 py-1">
                    <span class="text-white text-sm">{{ videoStats.fps }} FPS</span>
                  </div>
                  <div v-if="performanceStats.avg_inference_time" class="bg-black/50 backdrop-blur-sm rounded-lg px-3 py-1">
                    <span class="text-white text-sm">{{ performanceStats.avg_inference_time.toFixed(0) }}ms</span>
                  </div>
                </div>
                
                <!-- 当前预测显示 -->
                <div v-if="currentPrediction" class="absolute bottom-4 left-4 right-4">
                  <div class="bg-black/70 backdrop-blur-sm rounded-lg p-4">
                    <div class="flex items-center justify-between mb-2">
                      <span class="text-white font-medium">{{ currentPrediction.text }}</span>
                      <span class="text-white/80 text-sm">{{ (currentPrediction.confidence * 100).toFixed(1) }}%</span>
                    </div>
                    <div class="w-full bg-white/20 rounded-full h-2">
                      <div 
                        class="bg-gradient-to-r from-green-400 to-blue-500 h-2 rounded-full transition-all duration-300"
                        :style="{ width: `${currentPrediction.confidence * 100}%` }"
                      ></div>
                    </div>
                  </div>
                </div>
              </div>
              
              <!-- 加载状态 -->
              <div v-if="!isStreamActive" class="absolute inset-0 flex items-center justify-center bg-gray-900">
                <div class="text-center">
                  <LoadingSpinner v-if="isInitializing" type="instagram" size="lg" color="white" />
                  <div v-else class="space-y-4">
                    <svg class="mx-auto w-16 h-16 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    <p class="text-gray-400">点击开始实时手语识别</p>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 控制按钮 -->
            <div class="p-6 bg-white border-t border-gray-100">
              <div class="flex items-center justify-center space-x-4">
                <BaseButton
                  v-if="!isRealTimeActive"
                  variant="primary"
                  size="lg"
                  :loading="isInitializing"
                  @click="startRealTimeRecognition"
                >
                  <svg class="w-6 h-6 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                  开始实时识别
                </BaseButton>
                
                <BaseButton
                  v-else
                  variant="danger"
                  size="lg"
                  @click="stopRealTimeRecognition"
                >
                  <svg class="w-6 h-6 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 10h6v4H9V10z" />
                  </svg>
                  停止识别
                </BaseButton>
                
                <IconButton 
                  v-if="isRealTimeActive" 
                  variant="secondary" 
                  @click="resetSession"
                  title="重置会话"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                </IconButton>
              </div>
              
              <!-- 错误提示 -->
              <div v-if="error" class="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
                <p class="text-red-600 text-sm">{{ error }}</p>
                <button @click="clearError" class="text-red-500 text-xs mt-1 hover:underline">
                  清除错误
                </button>
              </div>
            </div>
          </BaseCard>
        </div>

        <!-- 右侧：翻译结果区域 -->
        <div class="flex flex-col space-y-6">
          <!-- 当前句子 -->
          <BaseCard class="flex-shrink-0">
            <div class="p-6">
              <h3 class="text-lg font-semibold text-gray-900 mb-4">当前句子</h3>
              
              <div v-if="currentSentence" class="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-xl p-4 min-h-[80px] flex items-center">
                <p class="text-xl font-medium text-gray-900 leading-relaxed">
                  {{ currentSentence }}
                </p>
              </div>
              
              <div v-else class="bg-gray-50 rounded-xl p-4 min-h-[80px] flex items-center justify-center">
                <p class="text-gray-500">开始手语识别以生成句子</p>
              </div>
              
              <!-- 句子控制 -->
              <div v-if="currentSentence" class="flex justify-between items-center mt-4">
                <button
                  @click="clearSentence"
                  class="text-sm text-gray-500 hover:text-gray-700"
                >
                  清空句子
                </button>
                <button
                  @click="copySentence"
                  class="text-sm text-indigo-600 hover:text-indigo-700"
                >
                  复制文本
                </button>
              </div>
            </div>
          </BaseCard>

          <!-- 完整手势历史 -->
          <BaseCard class="flex-1 overflow-hidden">
            <div class="p-6 h-full flex flex-col">
              <div class="flex items-center justify-between mb-4">
                <h3 class="text-lg font-semibold text-gray-900">手势历史</h3>
                <button
                  v-if="gestureHistory.length > 0"
                  @click="clearHistory"
                  class="text-sm text-gray-500 hover:text-gray-700"
                >
                  清空历史
                </button>
              </div>
              
              <div v-if="gestureHistory.length === 0" class="flex-1 flex items-center justify-center text-gray-500">
                <div class="text-center">
                  <svg class="mx-auto w-12 h-12 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                  <p>暂无手势历史</p>
                </div>
              </div>
              
              <div v-else class="flex-1 overflow-y-auto space-y-3">
                <TransitionGroup name="gesture-item" tag="div">
                  <div
                    v-for="gesture in gestureHistory.slice().reverse()"
                    :key="gesture.id"
                    class="gesture-item bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-all duration-200"
                  >
                    <div class="flex items-center justify-between mb-2">
                      <span class="font-medium text-gray-900">{{ gesture.text }}</span>
                      <span class="text-sm text-gray-500">{{ formatTime(gesture.timestamp) }}</span>
                    </div>
                    
                    <div class="flex items-center justify-between">
                      <div class="flex items-center space-x-2">
                        <span class="text-xs text-gray-500">置信度:</span>
                        <div class="w-16 bg-gray-200 rounded-full h-2">
                          <div 
                            class="h-2 rounded-full transition-all duration-300"
                            :class="confidenceColorClass(gesture.confidence)"
                            :style="{ width: `${gesture.confidence * 100}%` }"
                          ></div>
                        </div>
                        <span class="text-xs text-gray-500">{{ (gesture.confidence * 100).toFixed(1) }}%</span>
                      </div>
                      
                      <span v-if="gesture.duration" class="text-xs text-gray-400">
                        {{ gesture.duration.toFixed(1) }}s
                      </span>
                    </div>
                  </div>
                </TransitionGroup>
              </div>
            </div>
          </BaseCard>

          <!-- 性能统计 -->
          <BaseCard class="flex-shrink-0">
            <div class="p-6">
              <h3 class="text-lg font-semibold text-gray-900 mb-4">实时统计</h3>
              
              <div class="grid grid-cols-2 gap-4">
                <div class="text-center">
                  <div class="text-2xl font-bold text-indigo-600">{{ gestureHistory.length }}</div>
                  <div class="text-sm text-gray-500">识别手势</div>
                </div>
                
                <div class="text-center">
                  <div class="text-2xl font-bold text-green-600">
                    {{ performanceStats.avg_inference_time ? performanceStats.avg_inference_time.toFixed(0) : 0 }}ms
                  </div>
                  <div class="text-sm text-gray-500">平均延迟</div>
                </div>
                
                <div class="text-center">
                  <div class="text-2xl font-bold text-purple-600">{{ performanceStats.fps || 0 }}</div>
                  <div class="text-sm text-gray-500">处理帧率</div>
                </div>
                
                <div class="text-center">
                  <div class="text-2xl font-bold text-gray-600">
                    {{ performanceStats.error_rate ? (performanceStats.error_rate * 100).toFixed(1) : 0 }}%
                  </div>
                  <div class="text-sm text-gray-500">错误率</div>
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
        <h3 class="text-lg font-semibold text-gray-900">实时识别设置</h3>
      </template>
      
      <div class="space-y-6">
        <!-- WebSocket设置 -->
        <div>
          <h4 class="text-sm font-medium text-gray-900 mb-3">连接设置</h4>
          <div class="space-y-3">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">API地址</label>
              <input
                v-model="config.apiUrl"
                type="text"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                placeholder="ws://localhost:8080/ws/realtime"
              />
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
                v-model.number="config.videoWidth"
                type="number"
                min="320"
                max="1920"
                step="160"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">分辨率高度</label>
              <input
                v-model.number="config.videoHeight"
                type="number"
                min="240"
                max="1080"
                step="120"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">帧率(FPS)</label>
              <input
                v-model.number="config.fps"
                type="number"
                min="15"
                max="60"
                step="15"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">发送频率(ms)</label>
              <input
                v-model.number="config.frameInterval"
                type="number"
                min="50"
                max="500"
                step="50"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          </div>
        </div>
        
        <!-- 识别设置 -->
        <div>
          <h4 class="text-sm font-medium text-gray-900 mb-3">识别设置</h4>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">置信度阈值</label>
              <input
                v-model.number="config.confidenceThreshold"
                type="number"
                min="0.1"
                max="1.0"
                step="0.1"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            
            <div class="flex items-center">
              <input
                v-model="config.showCurrentPrediction"
                type="checkbox"
                class="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
              />
              <label class="ml-2 block text-sm text-gray-700">
                显示当前预测
              </label>
            </div>
          </div>
        </div>
        
        <!-- 视频录制设置 -->
        <div>
          <h4 class="text-sm font-medium text-gray-900 mb-3">视频录制设置</h4>
          <div class="space-y-3">
            <div class="flex items-center">
              <input
                v-model="config.enableVideoRecording"
                type="checkbox"
                class="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
              />
              <label class="ml-2 block text-sm text-gray-700">
                启用视频录制
              </label>
            </div>
            <div v-if="config.enableVideoRecording" class="ml-6 space-y-2">
              <div class="flex items-center">
                <input
                  v-model="config.videoRecordingInfo"
                  type="checkbox"
                  class="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                />
                <label class="ml-2 block text-sm text-gray-700">
                  显示录制状态信息
                </label>
              </div>
              <div v-if="videoRecordingStats.recording_enabled" class="text-xs text-gray-600 space-y-1">
                <div>总录制段落: {{ videoRecordingStats.total_segments }}</div>
                <div>录制时长: {{ (videoRecordingStats.total_recording_time / 60).toFixed(1) }} 分钟</div>
                <div v-if="lastVideoSegment" class="text-green-600">
                  最新段落: {{ lastVideoSegment.segment_id }}
                </div>
              </div>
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
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import BaseButton from '@/components/BaseButton.vue'
import BaseCard from '@/components/BaseCard.vue'
import BaseModal from '@/components/BaseModal.vue'
import IconButton from '@/components/IconButton.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'

// 接口定义
interface GestureResult {
  id: string
  text: string
  confidence: number
  timestamp: number
  duration?: number
  class_id: number
}

interface CurrentPrediction {
  text: string
  confidence: number
  class_id: number
}

interface PerformanceStats {
  fps: number
  avg_inference_time: number
  error_rate: number
  total_requests: number
  uptime: number
}

// 响应式数据
const videoRef = ref<HTMLVideoElement>()
const canvasRef = ref<HTMLCanvasElement>()
const showSettings = ref(false)
const isInitializing = ref(false)
const isStreamActive = ref(false)
const isRealTimeActive = ref(false)
const error = ref<string>('')

// WebSocket和连接状态
const ws = ref<WebSocket | null>(null)
const connectionState = ref<'disconnected' | 'connecting' | 'connected' | 'error'>('disconnected')
const reconnectAttempts = ref(0)
const maxReconnectAttempts = 5

// 识别结果
const currentPrediction = ref<CurrentPrediction | null>(null)
const currentSentence = ref<string>('')
const gestureHistory = ref<GestureResult[]>([])
const performanceStats = ref<PerformanceStats>({
  fps: 0,
  avg_inference_time: 0,
  error_rate: 0,
  total_requests: 0,
  uptime: 0
})

// 视频录制状态
const videoRecordingStats = ref({
  recording_enabled: false,
  current_recording: false,
  total_segments: 0,
  total_recording_time: 0
})
const lastVideoSegment = ref<any>(null)

// 视频处理
const stream = ref<MediaStream | null>(null)
const frameInterval = ref<NodeJS.Timeout>()

// 配置
const config = ref({
  apiUrl: 'ws://localhost:8080/ws/realtime',
  videoWidth: 640,
  videoHeight: 480,
  fps: 30,
  frameInterval: 50, // 50ms发送一帧 = 20FPS（提高频率）
  confidenceThreshold: 0.4, // 降低置信度阈值，增加识别敏感度
  showCurrentPrediction: true,
  enableVideoRecording: true, // 启用视频录制
  videoRecordingInfo: false // 显示录制信息
})

// 计算属性
const connectionStatusClasses = computed(() => {
  const baseClasses = 'w-2 h-2 rounded-full'
  switch (connectionState.value) {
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
  switch (connectionState.value) {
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

const videoStats = computed(() => ({
  fps: config.value.fps
}))

// 方法
const formatTime = (timestamp: number): string => {
  return new Date(timestamp).toLocaleTimeString('zh-CN', {
    hour12: false,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  })
}

const confidenceColorClass = (confidence: number): string => {
  if (confidence >= 0.8) return 'bg-green-500'
  if (confidence >= 0.6) return 'bg-yellow-500'
  return 'bg-red-500'
}

const onVideoReady = () => {
  console.log('视频准备就绪')
  isStreamActive.value = true
}

const startRealTimeRecognition = async () => {
  try {
    console.log('🚀 开始启动实时手语识别...')
    isInitializing.value = true
    error.value = ''
    
    // 1. 启动摄像头
    console.log('📷 1. 启动摄像头...')
    await startCamera()
    console.log('✅ 摄像头启动成功')
    
    // 2. 连接WebSocket
    console.log('🔌 2. 连接WebSocket...')
    await connectWebSocket()
    console.log('✅ WebSocket连接成功')
    
    // 3. 开始发送帧
    console.log('🎬 3. 开始帧捕获...')
    startFrameCapture()
    console.log('✅ 帧捕获已启动')
    
    isRealTimeActive.value = true
    isInitializing.value = false
    
    console.log('🎉 实时手语识别已启动成功!')
  } catch (err: any) {
    error.value = err.message || '启动实时识别失败'
    isInitializing.value = false
    console.error('❌ 启动实时识别失败:', err)
  }
}

const stopRealTimeRecognition = () => {
  isRealTimeActive.value = false
  
  // 停止帧捕获
  if (frameInterval.value) {
    clearInterval(frameInterval.value)
    frameInterval.value = undefined
  }
  
  // 关闭WebSocket连接
  if (ws.value) {
    ws.value.close()
    ws.value = null
  }
  
  // 停止摄像头
  stopCamera()
  
  connectionState.value = 'disconnected'
  currentPrediction.value = null
  
  console.log('实时手语识别已停止')
}

const startCamera = async (): Promise<void> => {
  try {
    // 检查摄像头权限状态
    if (navigator.permissions) {
      try {
        const permission = await navigator.permissions.query({ name: 'camera' as PermissionName })
        if (permission.state === 'denied') {
          throw new Error('摄像头权限被禁用，请在浏览器设置中允许摄像头访问')
        }
      } catch (permErr) {
        console.warn('无法检查摄像头权限状态:', permErr)
      }
    }

    // 添加超时机制防止无限等待
    const getUserMediaWithTimeout = async (constraints: MediaStreamConstraints, timeout: number = 10000): Promise<MediaStream> => {
      return new Promise((resolve, reject) => {
        const timeoutId = setTimeout(() => {
          reject(new Error('摄像头权限请求超时，请允许摄像头访问并重试'))
        }, timeout)

        navigator.mediaDevices.getUserMedia(constraints)
          .then((stream) => {
            clearTimeout(timeoutId)
            resolve(stream)
          })
          .catch((error) => {
            clearTimeout(timeoutId)
            // 提供更友好的错误消息
            let errorMessage = '摄像头启动失败'
            if (error.name === 'NotAllowedError') {
              errorMessage = '摄像头权限被拒绝，请允许摄像头访问'
            } else if (error.name === 'NotFoundError') {
              errorMessage = '未找到摄像头设备'
            } else if (error.name === 'NotReadableError') {
              errorMessage = '摄像头被其他应用占用'
            } else if (error.name === 'OverconstrainedError') {
              errorMessage = '摄像头不支持请求的设置'
            }
            reject(new Error(`${errorMessage}: ${error.message}`))
          })
      })
    }

    stream.value = await getUserMediaWithTimeout({
      video: {
        width: config.value.videoWidth,
        height: config.value.videoHeight,
        frameRate: config.value.fps,
        facingMode: 'user'
      },
      audio: false
    })
    
    if (videoRef.value) {
      videoRef.value.srcObject = stream.value
      await new Promise<void>((resolve, reject) => {
        if (videoRef.value) {
          videoRef.value.onloadedmetadata = () => resolve()
          videoRef.value.onerror = () => reject(new Error('视频流加载失败'))
          // 添加视频加载超时
          setTimeout(() => reject(new Error('视频流加载超时')), 5000)
        } else {
          reject(new Error('视频元素不可用'))
        }
      })
    }
  } catch (err: any) {
    // 确保清理资源
    if (stream.value) {
      stream.value.getTracks().forEach(track => track.stop())
      stream.value = null
    }
    throw new Error(`摄像头启动失败: ${err.message}`)
  }
}

const stopCamera = () => {
  if (stream.value) {
    stream.value.getTracks().forEach(track => track.stop())
    stream.value = null
  }
  
  if (videoRef.value) {
    videoRef.value.srcObject = null
  }
  
  isStreamActive.value = false
}

const connectWebSocket = (): Promise<void> => {
  return new Promise((resolve, reject) => {
    try {
      connectionState.value = 'connecting'
      ws.value = new WebSocket(config.value.apiUrl)
      
      ws.value.onopen = () => {
        connectionState.value = 'connected'
        reconnectAttempts.value = 0
        console.log('WebSocket已连接')
        resolve()
      }
      
      ws.value.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data)
          handleWebSocketMessage(message)
        } catch (err) {
          console.error('解析WebSocket消息失败:', err)
        }
      }
      
      ws.value.onclose = () => {
        connectionState.value = 'disconnected'
        console.log('WebSocket连接已关闭')
        
        // 如果仍在运行实时识别，尝试重连
        if (isRealTimeActive.value && reconnectAttempts.value < maxReconnectAttempts) {
          setTimeout(() => {
            reconnectAttempts.value++
            connectWebSocket().catch(console.error)
          }, 2000)
        }
      }
      
      ws.value.onerror = (err) => {
        connectionState.value = 'error'
        console.error('WebSocket错误:', err)
        reject(new Error('WebSocket连接失败'))
      }
      
      // 连接超时
      setTimeout(() => {
        if (connectionState.value === 'connecting') {
          ws.value?.close()
          reject(new Error('WebSocket连接超时'))
        }
      }, 10000)
      
    } catch (err: any) {
      reject(new Error(`WebSocket连接失败: ${err.message}`))
    }
  })
}

const handleWebSocketMessage = (message: any) => {
  switch (message.type) {
    case 'connection_established':
      console.log('服务器连接确认:', message.data)
      break
      
    case 'recognition_result':
      console.log('🎯 收到识别结果:', message.data)
      console.log('   - 类型:', message.data.type)
      console.log('   - 当前预测:', message.data.current_prediction)
      console.log('   - 完整手势:', message.data.completed_gesture)
      handleRecognitionResult(message.data)
      break
    
    case 'frame_received':
      console.log('📝 帧已接收:', message.data.message)
      // 帧已被服务器接收，但可能还在等待更多帧进行处理
      break
      
    case 'error':
      console.error('服务器错误:', message.data)
      error.value = message.data.message || '服务器错误'
      break
      
    case 'pong':
      // 心跳响应
      break
      
    default:
      console.log('未知消息类型:', message.type, message)
  }
}

const handleRecognitionResult = (data: any) => {
  // 更新性能统计
  if (data.performance) {
    performanceStats.value = {
      ...performanceStats.value,
      ...data.performance
    }
  }
  
  // 更新视频录制统计
  if (data.performance && data.performance.recording_enabled !== undefined) {
    videoRecordingStats.value = {
      ...videoRecordingStats.value,
      recording_enabled: data.performance.recording_enabled,
      current_recording: data.performance.current_recording || false,
      total_segments: data.performance.total_segments || 0,
      total_recording_time: data.performance.total_recording_time || 0
    }
  }
  
  // 处理视频段落信息
  if (data.video_segment) {
    lastVideoSegment.value = data.video_segment
    console.log('📹 保存了视频段落:', data.video_segment.segment_id, '路径:', data.video_segment.video_path)
  }
  
  // 更新当前预测（实时显示）
  if (data.current_prediction) {
    currentPrediction.value = {
      text: data.current_prediction.text,
      confidence: data.current_prediction.confidence,
      class_id: data.current_prediction.class_id
    }
    
    // 如果置信度足够高，立即添加到当前句子（实时增量输出）
    if (data.current_prediction.confidence >= 0.1 && data.current_prediction.text && data.current_prediction.text !== 'unknown') {
      // 避免重复添加同一个词
      const lastWord = currentSentence.value.split(' ').pop()
      if (lastWord !== data.current_prediction.text) {
        // 立即增量添加到当前句子
        console.log('📝 添加新单词到句子:', data.current_prediction.text, '置信度:', data.current_prediction.confidence)
        if (currentSentence.value.trim()) {
          currentSentence.value += ' ' + data.current_prediction.text
        } else {
          currentSentence.value = data.current_prediction.text
        }
        console.log('📝 当前句子已更新:', currentSentence.value)
        
        // 同时添加到手势历史
        const gesture: GestureResult = {
          id: `gesture_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
          text: data.current_prediction.text,
          confidence: data.current_prediction.confidence,
          timestamp: Date.now(),
          duration: 0,
          class_id: data.current_prediction.class_id
        }
        
        gestureHistory.value.push(gesture)
        
        // 限制历史记录数量
        if (gestureHistory.value.length > 100) {
          gestureHistory.value = gestureHistory.value.slice(-100)
        }
      }
    }
  }
  
  // 处理完整手势（备用逻辑）
  if (data.completed_gesture) {
    const gesture: GestureResult = {
      id: `gesture_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      text: data.completed_gesture.text,
      confidence: data.completed_gesture.confidence,
      timestamp: Date.now(),
      duration: data.completed_gesture.duration,
      class_id: data.completed_gesture.class_id
    }
    
    // 只有在当前预测没有处理时才处理完整手势
    if (gesture.confidence >= 0.1 && !data.current_prediction) {
      gestureHistory.value.push(gesture)
      
      // 立即更新当前句子（连续添加单词）
      if (currentSentence.value.trim()) {
        currentSentence.value += ' ' + gesture.text
      } else {
        currentSentence.value = gesture.text
      }
      
      // 限制历史记录数量
      if (gestureHistory.value.length > 100) {
        gestureHistory.value = gestureHistory.value.slice(-100)
      }
    }
  }
  
  // 处理服务器发送的句子更新
  if (data.current_sentence && data.current_sentence !== currentSentence.value) {
    currentSentence.value = data.current_sentence
  }
  
  // 处理中间预测（可选：显示正在识别的单词）
  if (data.partial_prediction && data.partial_prediction.confidence > 0.6) {
    // 可以在这里添加实时预测显示逻辑
    console.log('部分预测:', data.partial_prediction.text, '置信度:', data.partial_prediction.confidence)
  }
}

const startFrameCapture = () => {
  if (frameInterval.value) {
    clearInterval(frameInterval.value)
  }
  
  frameInterval.value = setInterval(() => {
    if (videoRef.value && canvasRef.value && ws.value && ws.value.readyState === WebSocket.OPEN) {
      captureAndSendFrame()
    }
  }, config.value.frameInterval)
}

const captureAndSendFrame = () => {
  try {
    if (!videoRef.value || !canvasRef.value) {
      console.warn('📷 视频或画布引用不可用')
      return
    }
    
    const canvas = canvasRef.value
    const ctx = canvas.getContext('2d')
    if (!ctx) {
      console.warn('📷 无法获取画布上下文')
      return
    }
    
    // 捕获视频帧到canvas
    ctx.drawImage(videoRef.value, 0, 0, 224, 224)
    
    // 转换为base64
    const frameData = canvas.toDataURL('image/jpeg', 0.8)
    
    // 发送到服务器
    if (ws.value && ws.value.readyState === WebSocket.OPEN) {
      console.log('📤 发送帧到服务器, 大小:', frameData.length, '字符')
      ws.value.send(JSON.stringify({
        type: 'frame',
        data: {
          frame: frameData,
          timestamp: Date.now()
        }
      }))
    } else {
      console.warn('⚠️ WebSocket连接不可用, 状态:', ws.value?.readyState)
    }
  } catch (err) {
    console.error('❌ 捕获和发送帧失败:', err)
  }
}

const resetSession = () => {
  if (ws.value && ws.value.readyState === WebSocket.OPEN) {
    ws.value.send(JSON.stringify({
      type: 'reset_session',
      data: {
        timestamp: Date.now()
      }
    }))
  }
  
  // 清空本地状态
  currentPrediction.value = null
  currentSentence.value = ''
  gestureHistory.value = []
}

const clearError = () => {
  error.value = ''
}

const clearSentence = () => {
  currentSentence.value = ''
}

const clearHistory = () => {
  gestureHistory.value = []
}

const copySentence = async () => {
  if (currentSentence.value) {
    try {
      await navigator.clipboard.writeText(currentSentence.value)
      // 可以添加一个提示
      console.log('句子已复制到剪贴板')
    } catch (err) {
      console.error('复制失败:', err)
    }
  }
}

const applySettings = () => {
  showSettings.value = false
  
  // 如果正在运行，重启以应用新设置
  if (isRealTimeActive.value) {
    stopRealTimeRecognition()
    nextTick(() => {
      startRealTimeRecognition()
    })
  }
}

// 生命周期
onMounted(() => {
  console.log('实时手语识别界面已加载')
})

onUnmounted(() => {
  stopRealTimeRecognition()
})
</script>

<style scoped>
/* 手势项动画 */
.gesture-item-enter-active,
.gesture-item-leave-active {
  transition: all 0.3s ease;
}

.gesture-item-enter-from {
  opacity: 0;
  transform: translateX(30px);
}

.gesture-item-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}

.gesture-item {
  transition: all 0.2s ease;
}

.gesture-item:hover {
  transform: translateY(-2px);
}
</style>