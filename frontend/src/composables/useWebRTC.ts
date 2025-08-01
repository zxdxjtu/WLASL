import { ref, reactive, onUnmounted } from 'vue'
import type { VideoConfig, PermissionState } from '@/types'

export function useWebRTC() {
  const stream = ref<MediaStream | null>(null)
  const isActive = ref(false)
  const isSupported = ref(!!navigator.mediaDevices?.getUserMedia)
  const error = ref<string | null>(null)
  
  const permissions = reactive({
    camera: 'prompt' as PermissionState,
    microphone: 'prompt' as PermissionState,
  })

  const videoConfig = reactive<VideoConfig>({
    width: 640,
    height: 480,
    fps: 30,
    facingMode: 'user',
  })

  // 检查浏览器支持
  const checkSupport = () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      error.value = '您的浏览器不支持摄像头功能，请使用现代浏览器'
      return false
    }
    return true
  }

  // 检查权限状态
  const checkPermissions = async () => {
    try {
      if ('permissions' in navigator) {
        const cameraPermission = await navigator.permissions.query({ name: 'camera' as PermissionName })
        permissions.camera = cameraPermission.state as PermissionState
        
        // 监听权限变化
        cameraPermission.onchange = () => {
          permissions.camera = cameraPermission.state as PermissionState
        }
      }
    } catch (err) {
      console.warn('无法检查权限状态:', err)
    }
  }

  // 获取视频约束
  const getVideoConstraints = () => {
    return {
      video: {
        width: { ideal: videoConfig.width },
        height: { ideal: videoConfig.height },
        frameRate: { ideal: videoConfig.fps },
        facingMode: videoConfig.facingMode,
        // 高级配置
        aspectRatio: videoConfig.width / videoConfig.height,
        resizeMode: 'crop-and-scale',
      },
      audio: false, // 手语翻译不需要音频
    }
  }

  // 启动摄像头
  const startCamera = async (): Promise<boolean> => {
    try {
      error.value = null
      
      if (!checkSupport()) {
        return false
      }

      await checkPermissions()
      
      const constraints = getVideoConstraints()
      console.log('请求摄像头访问权限...', constraints)
      
      const mediaStream = await navigator.mediaDevices.getUserMedia(constraints)
      
      stream.value = mediaStream
      isActive.value = true
      permissions.camera = 'granted'
      
      // 获取实际的视频配置
      const videoTrack = mediaStream.getVideoTracks()[0]
      if (videoTrack) {
        const settings = videoTrack.getSettings()
        videoConfig.width = settings.width || videoConfig.width
        videoConfig.height = settings.height || videoConfig.height
        videoConfig.fps = settings.frameRate || videoConfig.fps
        
        console.log('摄像头启动成功:', settings)
      }
      
      return true
    } catch (err: any) {
      console.error('启动摄像头失败:', err)
      isActive.value = false
      permissions.camera = 'denied'
      
      // 处理不同类型的错误
      switch (err.name) {
        case 'NotAllowedError':
          error.value = '摄像头访问被拒绝，请在浏览器设置中允许摄像头权限'
          break
        case 'NotFoundError':
          error.value = '未找到摄像头设备，请确保摄像头已连接'
          break
        case 'NotReadableError':
          error.value = '摄像头正在被其他应用使用，请关闭其他应用后重试'
          break
        case 'OverconstrainedError':
          error.value = '摄像头不支持请求的配置，正在尝试使用默认配置'
          // 尝试使用更宽松的约束
          return await startCameraWithFallback()
        default:
          error.value = `启动摄像头失败: ${err.message}`
      }
      
      return false
    }
  }

  // 使用备用配置启动摄像头
  const startCameraWithFallback = async (): Promise<boolean> => {
    try {
      const fallbackConstraints = {
        video: {
          facingMode: videoConfig.facingMode,
        },
        audio: false,
      }
      
      const mediaStream = await navigator.mediaDevices.getUserMedia(fallbackConstraints)
      stream.value = mediaStream
      isActive.value = true
      permissions.camera = 'granted'
      error.value = null
      
      console.log('使用备用配置启动摄像头成功')
      return true
    } catch (err: any) {
      error.value = `启动摄像头失败: ${err.message}`
      return false
    }
  }

  // 停止摄像头
  const stopCamera = () => {
    if (stream.value) {
      stream.value.getTracks().forEach(track => {
        track.stop()
      })
      stream.value = null
    }
    isActive.value = false
    error.value = null
    console.log('摄像头已停止')
  }

  // 切换摄像头（前置/后置）
  const switchCamera = async () => {
    if (!isActive.value) return false
    
    videoConfig.facingMode = videoConfig.facingMode === 'user' ? 'environment' : 'user'
    
    // 重新启动摄像头
    stopCamera()
    return await startCamera()
  }

  // 更新视频配置
  const updateConfig = async (newConfig: Partial<VideoConfig>) => {
    Object.assign(videoConfig, newConfig)
    
    if (isActive.value) {
      // 重新启动摄像头以应用新配置
      stopCamera()
      return await startCamera()
    }
    
    return true
  }

  // 获取可用的摄像头设备
  const getAvailableCameras = async () => {
    try {
      const devices = await navigator.mediaDevices.enumerateDevices()
      return devices.filter(device => device.kind === 'videoinput')
    } catch (err) {
      console.error('获取摄像头设备列表失败:', err)
      return []
    }
  }

  // 检查设备能力
  const getCapabilities = () => {
    if (!stream.value) return null
    
    const videoTrack = stream.value.getVideoTracks()[0]
    if (!videoTrack) return null
    
    return videoTrack.getCapabilities()
  }

  // 组件卸载时清理
  onUnmounted(() => {
    stopCamera()
  })

  return {
    // 状态
    stream,
    isActive,
    isSupported,
    error,
    permissions,
    videoConfig,
    
    // 方法
    startCamera,
    stopCamera,
    switchCamera,
    updateConfig,
    getAvailableCameras,
    getCapabilities,
    checkPermissions,
  }
}