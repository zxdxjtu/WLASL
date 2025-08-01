import { ref, reactive } from 'vue'

/**
 * 实时手语识别 Composable
 * Real-time Sign Language Recognition Composable
 */

export interface GestureResult {
  id: string
  text: string
  confidence: number
  timestamp: number
  duration?: number
  class_id: number
}

export interface CurrentPrediction {
  text: string
  confidence: number
  class_id: number
}

export interface PerformanceStats {
  fps: number
  avg_inference_time: number
  error_rate: number
  total_requests: number
  uptime: number
}

export interface RealtimeConfig {
  apiUrl: string
  videoWidth: number
  videoHeight: number
  fps: number
  frameInterval: number
  confidenceThreshold: number
  showCurrentPrediction: boolean
}

export interface ConnectionState {
  status: 'disconnected' | 'connecting' | 'connected' | 'error'
  reconnectAttempts: number
  maxReconnectAttempts: number
  error?: string
}

export const useRealtimeRecognition = () => {
  // 状态管理
  const isActive = ref(false)
  const isInitializing = ref(false)
  
  // WebSocket连接
  const ws = ref<WebSocket | null>(null)
  const connectionState = reactive<ConnectionState>({
    status: 'disconnected',
    reconnectAttempts: 0,
    maxReconnectAttempts: 5
  })
  
  // 视频流处理
  const stream = ref<MediaStream | null>(null)
  const videoElement = ref<HTMLVideoElement | null>(null)
  const canvasElement = ref<HTMLCanvasElement | null>(null)
  const frameInterval = ref<NodeJS.Timeout>()
  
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
  
  // 配置
  const config = reactive<RealtimeConfig>({
    apiUrl: 'ws://localhost:8080/ws/realtime',
    videoWidth: 640,
    videoHeight: 480,
    fps: 30,
    frameInterval: 100,
    confidenceThreshold: 0.6,
    showCurrentPrediction: true
  })
  
  // 初始化摄像头
  const initializeCamera = async (videoEl: HTMLVideoElement, canvasEl: HTMLCanvasElement) => {
    try {
      videoElement.value = videoEl
      canvasElement.value = canvasEl
      
      stream.value = await navigator.mediaDevices.getUserMedia({
        video: {
          width: config.videoWidth,
          height: config.videoHeight,
          frameRate: config.fps,
          facingMode: 'user'
        },
        audio: false
      })
      
      videoEl.srcObject = stream.value
      
      return new Promise<void>((resolve, reject) => {
        videoEl.onloadedmetadata = () => resolve()
        videoEl.onerror = () => reject(new Error('视频加载失败'))
        
        // 超时处理
        setTimeout(() => reject(new Error('视频加载超时')), 10000)
      })
      
    } catch (error: any) {
      throw new Error(`摄像头初始化失败: ${error.message}`)
    }
  }
  
  // 停止摄像头
  const stopCamera = () => {
    if (stream.value) {
      stream.value.getTracks().forEach(track => track.stop())
      stream.value = null
    }
    
    if (videoElement.value) {
      videoElement.value.srcObject = null
    }
  }
  
  // 连接WebSocket
  const connectWebSocket = (): Promise<void> => {
    return new Promise((resolve, reject) => {
      try {
        connectionState.status = 'connecting'
        connectionState.error = undefined
        
        ws.value = new WebSocket(config.apiUrl)
        
        // 连接成功
        ws.value.onopen = () => {
          connectionState.status = 'connected'
          connectionState.reconnectAttempts = 0
          console.log('WebSocket连接成功')
          resolve()
        }
        
        // 接收消息
        ws.value.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data)
            handleMessage(message)
          } catch (error) {
            console.error('解析WebSocket消息失败:', error)
          }
        }
        
        // 连接关闭
        ws.value.onclose = (event) => {
          connectionState.status = 'disconnected'
          console.log('WebSocket连接关闭:', event.code, event.reason)
          
          // 如果仍在运行，尝试重连
          if (isActive.value && connectionState.reconnectAttempts < connectionState.maxReconnectAttempts) {
            setTimeout(() => {
              connectionState.reconnectAttempts++
              console.log(`尝试重连 (${connectionState.reconnectAttempts}/${connectionState.maxReconnectAttempts})`)
              connectWebSocket().catch(console.error)
            }, 2000 * connectionState.reconnectAttempts) // 指数退避
          }
        }
        
        // 连接错误
        ws.value.onerror = (error) => {
          connectionState.status = 'error'
          connectionState.error = 'WebSocket连接错误'
          console.error('WebSocket错误:', error)
          reject(new Error('WebSocket连接失败'))
        }
        
        // 连接超时
        setTimeout(() => {
          if (connectionState.status === 'connecting') {
            ws.value?.close()
            reject(new Error('WebSocket连接超时'))
          }
        }, 10000)
        
      } catch (error: any) {
        connectionState.status = 'error'
        connectionState.error = error.message
        reject(error)
      }
    })
  }
  
  // 处理WebSocket消息
  const handleMessage = (message: any) => {
    switch (message.type) {
      case 'connection_established':
        console.log('服务器连接确认:', message.data)
        break
        
      case 'recognition_result':
        handleRecognitionResult(message.data)
        break
        
      case 'error':
        console.error('服务器错误:', message.data)
        connectionState.error = message.data.message || '服务器错误'
        break
        
      case 'session_reset':
        console.log('会话重置成功')
        resetLocalState()
        break
        
      case 'pong':
        // 心跳响应
        break
        
      default:
        console.log('未知消息类型:', message.type, message)
    }
  }
  
  // 处理识别结果
  const handleRecognitionResult = (data: any) => {
    // 更新性能统计
    if (data.performance) {
      performanceStats.value = {
        ...performanceStats.value,
        ...data.performance
      }
    }
    
    // 更新当前预测
    if (data.current_prediction && config.showCurrentPrediction) {
      currentPrediction.value = {
        text: data.current_prediction.text,
        confidence: data.current_prediction.confidence,
        class_id: data.current_prediction.class_id
      }
    }
    
    // 处理完整手势
    if (data.completed_gesture) {
      const gesture: GestureResult = {
        id: `gesture_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        text: data.completed_gesture.text,
        confidence: data.completed_gesture.confidence,
        timestamp: Date.now(),
        duration: data.completed_gesture.duration,
        class_id: data.completed_gesture.class_id
      }
      
      // 只添加置信度高于阈值的手势
      if (gesture.confidence >= config.confidenceThreshold) {
        gestureHistory.value.push(gesture)
        
        // 限制历史记录数量
        if (gestureHistory.value.length > 100) {
          gestureHistory.value = gestureHistory.value.slice(-100)
        }
      }
    }
    
    // 更新当前句子
    if (data.current_sentence) {
      currentSentence.value = data.current_sentence
    }
  }
  
  // 开始帧捕获
  const startFrameCapture = () => {
    if (frameInterval.value) {
      clearInterval(frameInterval.value)
    }
    
    frameInterval.value = setInterval(() => {
      if (isActive.value && canvasElement.value && videoElement.value && 
          ws.value && ws.value.readyState === WebSocket.OPEN) {
        captureAndSendFrame()
      }
    }, config.frameInterval)
  }
  
  // 停止帧捕获
  const stopFrameCapture = () => {
    if (frameInterval.value) {
      clearInterval(frameInterval.value)
      frameInterval.value = undefined
    }
  }
  
  // 捕获并发送帧
  const captureAndSendFrame = () => {
    try {
      if (!videoElement.value || !canvasElement.value) return
      
      const canvas = canvasElement.value
      const ctx = canvas.getContext('2d')
      if (!ctx) return
      
      // 确保canvas尺寸正确
      canvas.width = 224
      canvas.height = 224
      
      // 捕获视频帧到canvas
      ctx.drawImage(videoElement.value, 0, 0, 224, 224)
      
      // 转换为base64
      const frameData = canvas.toDataURL('image/jpeg', 0.8)
      
      // 发送到服务器
      if (ws.value && ws.value.readyState === WebSocket.OPEN) {
        ws.value.send(JSON.stringify({
          type: 'frame',
          data: {
            frame: frameData,
            timestamp: Date.now()
          }
        }))
      }
    } catch (error) {
      console.error('捕获和发送帧失败:', error)
    }
  }
  
  // 发送心跳
  const sendHeartbeat = () => {
    if (ws.value && ws.value.readyState === WebSocket.OPEN) {
      ws.value.send(JSON.stringify({
        type: 'ping',
        data: {
          timestamp: Date.now()
        }
      }))
    }
  }
  
  // 重置会话
  const resetSession = () => {
    if (ws.value && ws.value.readyState === WebSocket.OPEN) {
      ws.value.send(JSON.stringify({
        type: 'reset_session',
        data: {
          timestamp: Date.now()
        }
      }))
    }
    
    resetLocalState()
  }
  
  // 重置本地状态
  const resetLocalState = () => {
    currentPrediction.value = null
    currentSentence.value = ''
    gestureHistory.value = []
  }
  
  // 获取统计信息
  const getStats = () => {
    if (ws.value && ws.value.readyState === WebSocket.OPEN) {
      ws.value.send(JSON.stringify({
        type: 'get_stats',
        data: {
          timestamp: Date.now()
        }
      }))
    }
  }
  
  // 开始实时识别
  const start = async (videoEl: HTMLVideoElement, canvasEl: HTMLCanvasElement) => {
    try {
      isInitializing.value = true
      connectionState.error = undefined
      
      // 1. 初始化摄像头
      await initializeCamera(videoEl, canvasEl)
      
      // 2. 连接WebSocket
      await connectWebSocket()
      
      // 3. 开始帧捕获
      startFrameCapture()
      
      // 4. 开始心跳
      const heartbeatInterval = setInterval(() => {
        if (isActive.value) {
          sendHeartbeat()
        } else {
          clearInterval(heartbeatInterval)
        }
      }, 30000) // 30秒心跳
      
      isActive.value = true
      isInitializing.value = false
      
      console.log('实时手语识别已启动')
      
    } catch (error: any) {
      isInitializing.value = false
      connectionState.error = error.message
      throw error
    }
  }
  
  // 停止实时识别
  const stop = () => {
    isActive.value = false
    
    // 停止帧捕获
    stopFrameCapture()
    
    // 关闭WebSocket
    if (ws.value) {
      ws.value.close()
      ws.value = null
    }
    
    // 停止摄像头
    stopCamera()
    
    // 重置状态
    connectionState.status = 'disconnected'
    connectionState.error = undefined
    resetLocalState()
    
    console.log('实时手语识别已停止')
  }
  
  // 更新配置
  const updateConfig = (newConfig: Partial<RealtimeConfig>) => {
    Object.assign(config, newConfig)
  }
  
  // 清空手势历史
  const clearHistory = () => {
    gestureHistory.value = []
  }
  
  // 清空当前句子
  const clearSentence = () => {
    currentSentence.value = ''
  }
  
  // 复制句子到剪贴板
  const copySentence = async (): Promise<boolean> => {
    if (!currentSentence.value) return false
    
    try {
      await navigator.clipboard.writeText(currentSentence.value)
      return true
    } catch (error) {
      console.error('复制到剪贴板失败:', error)
      return false
    }
  }
  
  return {
    // 状态
    isActive,
    isInitializing,
    connectionState,
    
    // 数据
    currentPrediction,
    currentSentence,
    gestureHistory,
    performanceStats,
    
    // 配置
    config,
    
    // 方法
    start,
    stop,
    resetSession,
    getStats,
    updateConfig,
    clearHistory,
    clearSentence,
    copySentence
  }
}