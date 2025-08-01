import { ref, reactive } from 'vue'
import type { TranslationResult, WebSocketMessage } from '@/types'

// 环境配置
const getApiUrl = () => {
  // 使用真实的I3D API服务器
  return import.meta.env.VITE_WEBSOCKET_URL || 'ws://localhost:8080/ws/translate'
}

export function useTranslation() {
  const isConnected = ref(false)
  const isTranslating = ref(false)
  const error = ref<string | null>(null)
  const translations = ref<TranslationResult[]>([])
  const connectionState = ref<'disconnected' | 'connecting' | 'connected' | 'error'>('disconnected')
  
  const config = reactive({
    apiUrl: getApiUrl(),
    reconnectAttempts: 5,
    reconnectDelay: 1000,
    maxRetries: 3,
    timeout: 30000, // 30秒连接超时
  })
  
  const stats = reactive({
    totalTranslations: 0,
    successfulTranslations: 0,
    failedTranslations: 0,
    averageLatency: 0,
    lastLatency: 0,
  })

  let ws: WebSocket | null = null
  let reconnectCount = 0
  let reconnectTimer: NodeJS.Timeout | null = null

  // 连接WebSocket
  const connect = (): Promise<boolean> => {
    return new Promise((resolve) => {
      try {
        connectionState.value = 'connecting'
        error.value = null
        console.log('正在连接WebSocket服务器:', config.apiUrl)
        
        // 设置连接超时
        const connectTimeout = setTimeout(() => {
          if (ws && ws.readyState === WebSocket.CONNECTING) {
            ws.close()
            connectionState.value = 'error'
            error.value = '连接超时：服务器无响应，请检查网络连接或稍后重试'
            resolve(false)
          }
        }, config.timeout)
        
        ws = new WebSocket(config.apiUrl)
        
        ws.onopen = () => {
          clearTimeout(connectTimeout)
          console.log('✅ WebSocket连接成功')
          isConnected.value = true
          connectionState.value = 'connected'
          error.value = null
          reconnectCount = 0
          resolve(true)
        }
        
        ws.onmessage = (event) => {
          handleMessage(event.data)
        }
        
        ws.onclose = (event) => {
          clearTimeout(connectTimeout)
          console.log('❌ WebSocket连接关闭:', event.code, event.reason)
          isConnected.value = false
          connectionState.value = 'disconnected'
          
          // 根据关闭代码提供更具体的错误信息
          if (!event.wasClean) {
            switch (event.code) {
              case 1006:
                error.value = '连接异常断开：可能是网络问题或服务器故障'
                break
              case 1000:
                error.value = null // 正常关闭
                break
              default:
                error.value = `连接关闭 (代码: ${event.code}): ${event.reason || '未知原因'}`
            }
            
            if (reconnectCount < config.reconnectAttempts) {
              scheduleReconnect()
            }
          }
        }
        
        ws.onerror = (event) => {
          clearTimeout(connectTimeout)
          console.error('🔥 WebSocket错误:', event)
          connectionState.value = 'error'
          
          // 提供更友好的错误信息
          const url = new URL(config.apiUrl)
          if (url.hostname === 'localhost' || url.hostname === '127.0.0.1') {
            error.value = '无法连接到I3D服务器，请确保:\n1. I3D API服务器已启动 (python backend/start_server.py)\n2. 端口8080未被占用\n3. PyTorch和相关依赖已安装'
          } else {
            error.value = '无法连接到I3D服务器，请检查:\n1. 网络连接是否正常\n2. I3D服务器是否在线\n3. URL配置是否正确'
          }
          
          resolve(false)
        }
        
      } catch (err: any) {
        connectionState.value = 'error'
        console.error('创建WebSocket连接失败:', err)
        error.value = `连接创建失败: ${err.message}`
        resolve(false)
      }
    })
  }

  // 处理接收到的消息
  const handleMessage = (data: string) => {
    try {
      const message: WebSocketMessage = JSON.parse(data)
      
      switch (message.type) {
        case 'translation_result':
          handleTranslationResult(message.data)
          break
        case 'error':
          handleError(message.data)
          break
        case 'status':
          console.log('服务器状态:', message.data)
          break
        default:
          console.warn('未知消息类型:', message.type)
      }
    } catch (err) {
      console.error('解析WebSocket消息失败:', err)
    }
  }

  // 处理翻译结果
  const handleTranslationResult = (data: any) => {
    const endTime = performance.now()
    const startTime = data.timestamp || endTime
    const latency = endTime - startTime

    const result: TranslationResult = {
      id: data.id || Date.now().toString(),
      text: data.text || '',
      confidence: data.confidence || 0,
      timestamp: data.timestamp || Date.now(),
      processingTime: data.processingTime || 0,
      model: data.model || 'I3D',
      alternatives: data.alternatives || [],
    }

    translations.value.unshift(result)
    
    // 保持最近100条翻译记录
    if (translations.value.length > 100) {
      translations.value = translations.value.slice(0, 100)
    }

    // 更新统计信息
    stats.totalTranslations++
    stats.successfulTranslations++
    stats.lastLatency = latency
    stats.averageLatency = (stats.averageLatency + latency) / 2
    
    isTranslating.value = false
    console.log('翻译完成:', result)
  }

  // 处理错误
  const handleError = (data: any) => {
    console.error('翻译错误:', data)
    error.value = data.message || '翻译失败'
    stats.failedTranslations++
    isTranslating.value = false
  }

  // 调度重连
  const scheduleReconnect = () => {
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
    }
    
    reconnectCount++
    const delay = config.reconnectDelay * Math.pow(2, reconnectCount - 1) // 指数退避
    
    console.log(`${delay}ms后尝试重连 (${reconnectCount}/${config.reconnectAttempts})`)
    
    reconnectTimer = setTimeout(() => {
      connect()
    }, delay)
  }

  // 发送翻译请求
  const translateFrameSequence = async (sequenceData: string, metadata?: any): Promise<boolean> => {
    if (!isConnected.value || !ws) {
      error.value = 'WebSocket未连接'
      return false
    }

    if (isTranslating.value) {
      console.warn('翻译正在进行中，跳过此次请求')
      return false
    }

    try {
      isTranslating.value = true
      error.value = null

      const message: WebSocketMessage = {
        type: 'translate_request',
        data: {
          id: Date.now().toString(),
          sequenceData,
          timestamp: Date.now(),
          frameCount: 16,
          width: 224,
          height: 224,
          ...metadata,
        },
      }

      ws.send(JSON.stringify(message))
      console.log('发送翻译请求:', message.data.id)
      return true
      
    } catch (err: any) {
      console.error('发送翻译请求失败:', err)
      error.value = `发送请求失败: ${err.message}`
      isTranslating.value = false
      return false
    }
  }

  // 断开连接
  const disconnect = () => {
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
    
    if (ws) {
      ws.close(1000, 'Client disconnect')
      ws = null
    }
    
    isConnected.value = false
    isTranslating.value = false
    reconnectCount = 0
  }

  // 清空翻译历史
  const clearTranslations = () => {
    translations.value = []
    stats.totalTranslations = 0
    stats.successfulTranslations = 0
    stats.failedTranslations = 0
  }

  // 重试连接
  const retry = async () => {
    disconnect()
    await new Promise(resolve => setTimeout(resolve, 1000))
    return await connect()
  }

  // 获取最新翻译结果
  const getLatestTranslation = (): TranslationResult | null => {
    return translations.value[0] || null
  }

  // 获取翻译历史
  const getTranslationHistory = (limit?: number): TranslationResult[] => {
    return limit ? translations.value.slice(0, limit) : [...translations.value]
  }

  // 获取统计信息
  const getStats = () => {
    return {
      ...stats,
      successRate: stats.totalTranslations > 0 
        ? (stats.successfulTranslations / stats.totalTranslations * 100).toFixed(1) 
        : '0',
      isConnected: isConnected.value,
      isTranslating: isTranslating.value,
    }
  }

  // 测试连接
  const testConnection = async (): Promise<boolean> => {
    if (!isConnected.value || !ws) {
      return false
    }

    try {
      const testMessage: WebSocketMessage = {
        type: 'ping',
        data: { timestamp: Date.now() },
      }
      
      ws.send(JSON.stringify(testMessage))
      return true
    } catch (err) {
      console.error('测试连接失败:', err)
      return false
    }
  }


  // 获取详细的连接状态
  const getConnectionInfo = () => {
    return {
      state: connectionState.value,
      url: config.apiUrl,
      isConnected: isConnected.value,
      reconnectCount,
      error: error.value,
      uptime: ws ? 'Connected' : 'Disconnected',
    }
  }

  return {
    // 状态
    isConnected,
    isTranslating,
    error,
    translations,
    config,
    stats,
    connectionState,
    
    // 方法
    connect,
    disconnect,
    translateFrameSequence,
    clearTranslations,
    retry,
    getLatestTranslation,
    getTranslationHistory,
    getStats,
    testConnection,
    getConnectionInfo,
  }
}