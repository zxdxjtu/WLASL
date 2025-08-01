// 翻译结果类型
export interface PredictionResult {
  class_id: number
  word: string
  confidence: number
  start_time?: number
  end_time?: number
}

export interface TranslationResult {
  id: string
  text: string
  confidence: number
  timestamp: number
  processingTime: number
  model: string
  alternatives?: Array<{
    text: string
    confidence: number
  }>
}

export interface TranslationResponse {
  success: boolean
  predictions?: PredictionResult[]
  timestamp: string
  processing_time?: number
  error?: string
}

// WebSocket消息类型
export interface WebSocketMessage {
  type: string
  data: any
  timestamp: string
  request_id?: string
  success?: boolean
  error?: string
}

// 视频配置类型
export interface VideoConfig {
  width: number
  height: number
  fps: number
  facingMode?: 'user' | 'environment'
}

// 用户设置类型
export interface UserSettings {
  theme: 'light' | 'dark' | 'auto'
  language: 'zh-CN' | 'en-US'
  videoQuality: 'low' | 'medium' | 'high'
  autoSaveHistory: boolean
  soundEnabled: boolean
}

// 应用状态类型
export type AppStatus = 'idle' | 'connecting' | 'ready' | 'recording' | 'processing' | 'error'

// 摄像头权限状态
export type PermissionState = 'granted' | 'denied' | 'prompt'

// 通知类型
export interface Notification {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  message: string
  duration?: number
  persistent?: boolean
}

// 学习进度类型
export interface LearningProgress {
  totalWords: number
  completedWords: number
  accuracy: number
  streakDays: number
  lastPracticed: string
}

// 词汇信息类型
export interface VocabularyWord {
  class_id: number
  word: string
  category: string
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  description: string
  demoVideoUrl?: string
  relatedWords?: string[]
}

// API响应基础类型
export interface ApiResponse<T = any> {
  success: boolean
  data?: T
  error?: {
    code: string
    message: string
    details?: any
  }
  timestamp: string
}