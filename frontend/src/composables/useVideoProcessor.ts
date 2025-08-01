import { ref, reactive } from 'vue'

export function useVideoProcessor() {
  const isProcessing = ref(false)
  const frameBuffer = ref<ImageData[]>([])
  const bufferSize = 16 // I3D模型需要的帧序列长度
  
  const processingStats = reactive({
    framesProcessed: 0,
    averageProcessingTime: 0,
    lastFrameTime: 0,
    fps: 0,
  })

  // 从视频元素捕获帧
  const captureFrame = (videoElement: HTMLVideoElement, canvas?: HTMLCanvasElement): ImageData | null => {
    try {
      if (!videoElement || videoElement.readyState < 2) {
        return null
      }

      // 创建或使用现有的canvas
      const canvasElement = canvas || document.createElement('canvas')
      const ctx = canvasElement.getContext('2d')
      
      if (!ctx) {
        console.error('无法获取Canvas上下文')
        return null
      }

      // 设置canvas尺寸匹配视频
      canvasElement.width = videoElement.videoWidth || 640
      canvasElement.height = videoElement.videoHeight || 480

      // 绘制视频帧到canvas
      ctx.drawImage(videoElement, 0, 0, canvasElement.width, canvasElement.height)
      
      // 获取图像数据
      const imageData = ctx.getImageData(0, 0, canvasElement.width, canvasElement.height)
      
      // 更新统计信息
      const now = performance.now()
      if (processingStats.lastFrameTime > 0) {
        const timeDiff = now - processingStats.lastFrameTime
        processingStats.fps = Math.round(1000 / timeDiff)
      }
      processingStats.lastFrameTime = now
      processingStats.framesProcessed++
      
      return imageData
    } catch (error) {
      console.error('捕获视频帧失败:', error)
      return null
    }
  }

  // 预处理帧数据 (调整大小、归一化等)
  const preprocessFrame = (imageData: ImageData, targetWidth = 224, targetHeight = 224): Float32Array => {
    const canvas = document.createElement('canvas')
    const ctx = canvas.getContext('2d')!
    
    canvas.width = targetWidth
    canvas.height = targetHeight
    
    // 创建临时canvas用于调整大小
    const tempCanvas = document.createElement('canvas')
    const tempCtx = tempCanvas.getContext('2d')!
    tempCanvas.width = imageData.width
    tempCanvas.height = imageData.height
    
    // 将imageData绘制到临时canvas
    tempCtx.putImageData(imageData, 0, 0)
    
    // 调整大小到目标尺寸
    ctx.drawImage(tempCanvas, 0, 0, targetWidth, targetHeight)
    
    // 获取调整后的图像数据
    const resizedImageData = ctx.getImageData(0, 0, targetWidth, targetHeight)
    const data = resizedImageData.data
    
    // 转换为Float32Array并归一化到[-1, 1]
    const processedData = new Float32Array(targetWidth * targetHeight * 3)
    
    for (let i = 0; i < data.length; i += 4) {
      const pixelIndex = i / 4
      const r = data[i] / 255.0 * 2 - 1     // Red
      const g = data[i + 1] / 255.0 * 2 - 1 // Green  
      const b = data[i + 2] / 255.0 * 2 - 1 // Blue
      
      // RGB格式存储
      processedData[pixelIndex * 3] = r
      processedData[pixelIndex * 3 + 1] = g
      processedData[pixelIndex * 3 + 2] = b
    }
    
    return processedData
  }

  // 将帧添加到缓冲区
  const addFrameToBuffer = (imageData: ImageData) => {
    frameBuffer.value.push(imageData)
    
    // 保持缓冲区大小
    if (frameBuffer.value.length > bufferSize) {
      frameBuffer.value.shift()
    }
  }

  // 检查缓冲区是否已满
  const isBufferReady = (): boolean => {
    return frameBuffer.value.length >= bufferSize
  }

  // 获取处理后的帧序列
  const getProcessedSequence = (): Float32Array | null => {
    if (!isBufferReady()) {
      return null
    }

    const sequenceData = new Float32Array(bufferSize * 224 * 224 * 3)
    
    frameBuffer.value.forEach((imageData, frameIndex) => {
      const processedFrame = preprocessFrame(imageData)
      const frameOffset = frameIndex * 224 * 224 * 3
      sequenceData.set(processedFrame, frameOffset)
    })
    
    return sequenceData
  }

  // 将Float32Array转换为Base64字符串（用于传输）
  const arrayToBase64 = (array: Float32Array): string => {
    const uint8Array = new Uint8Array(array.buffer)
    let binary = ''
    uint8Array.forEach(byte => {
      binary += String.fromCharCode(byte)
    })
    return btoa(binary)
  }

  // 将ImageData转换为Base64 JPEG
  const imageDataToBase64 = (imageData: ImageData, quality = 0.8): string => {
    const canvas = document.createElement('canvas')
    const ctx = canvas.getContext('2d')!
    
    canvas.width = imageData.width
    canvas.height = imageData.height
    ctx.putImageData(imageData, 0, 0)
    
    return canvas.toDataURL('image/jpeg', quality)
  }

  // 处理视频帧并准备发送
  const processFrameForTransmission = (videoElement: HTMLVideoElement, canvas?: HTMLCanvasElement) => {
    const startTime = performance.now()
    
    try {
      // 捕获帧
      const imageData = captureFrame(videoElement, canvas)
      if (!imageData) {
        return null
      }

      // 添加到缓冲区
      addFrameToBuffer(imageData)

      // 如果缓冲区未满，返回null
      if (!isBufferReady()) {
        return null
      }

      // 获取处理后的序列
      const processedSequence = getProcessedSequence()
      if (!processedSequence) {
        return null
      }

      // 转换为可传输的格式
      const base64Data = arrayToBase64(processedSequence)
      
      // 更新处理时间统计
      const processingTime = performance.now() - startTime
      processingStats.averageProcessingTime = 
        (processingStats.averageProcessingTime + processingTime) / 2

      return {
        sequenceData: base64Data,
        frameCount: bufferSize,
        width: 224,
        height: 224,
        timestamp: Date.now(),
        processingTime,
      }
    } catch (error) {
      console.error('处理视频帧失败:', error)
      return null
    }
  }

  // 清空缓冲区
  const clearBuffer = () => {
    frameBuffer.value = []
  }

  // 获取处理统计信息
  const getStats = () => {
    return {
      ...processingStats,
      bufferSize: frameBuffer.value.length,
      bufferFilled: (frameBuffer.value.length / bufferSize) * 100,
    }
  }

  return {
    // 状态
    isProcessing,
    frameBuffer,
    processingStats,
    
    // 方法
    captureFrame,
    preprocessFrame,
    addFrameToBuffer,
    isBufferReady,
    getProcessedSequence,
    processFrameForTransmission,
    imageDataToBase64,
    clearBuffer,
    getStats,
  }
}