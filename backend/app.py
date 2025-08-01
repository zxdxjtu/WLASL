#!/usr/bin/env python3
"""
Real I3D Sign Language Translation API Server
真实的I3D手语翻译API服务器

This server integrates the actual I3D model for sign language recognition.
此服务器集成了真实的I3D模型进行手语识别。
"""

import os
import sys
import json
import asyncio
import base64
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
import traceback

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import websockets

# 添加I3D模型路径
sys.path.append(os.path.join(os.path.dirname(__file__), '../code/I3D'))

try:
    from pytorch_i3d import InceptionI3d
    import videotransforms
    from torchvision import transforms
except ImportError as e:
    print(f"Error importing I3D modules: {e}")
    print("Please ensure the I3D code is in the correct path")
    sys.exit(1)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 应用配置
class Config:
    MODEL_WEIGHTS_PATH = os.environ.get('I3D_WEIGHTS_PATH', '../models/nslt_2000.pt')
    NUM_CLASSES = int(os.environ.get('NUM_CLASSES', '2000'))
    DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
    MAX_CONNECTIONS = int(os.environ.get('MAX_CONNECTIONS', '10'))
    FRAME_BUFFER_SIZE = 16  # I3D需要的帧序列长度
    TARGET_HEIGHT = 224
    TARGET_WIDTH = 224
    VOCABULARY_PATH = os.environ.get('VOCABULARY_PATH', '../start_kit/WLASL_v0.3.json')

config = Config()

# 创建FastAPI应用
app = FastAPI(
    title="I3D Sign Language Translation API",
    description="Real-time sign language translation using I3D model",
    version="1.0.0"
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class I3DModel:
    """I3D模型封装类"""
    
    def __init__(self):
        self.model = None
        self.device = torch.device(config.DEVICE)
        self.vocabulary = {}
        self.transforms = None
        self._load_vocabulary()
        self._setup_transforms()
        
    def _load_vocabulary(self):
        """加载词汇表"""
        try:
            if os.path.exists(config.VOCABULARY_PATH):
                with open(config.VOCABULARY_PATH, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # 构建class_id到gloss的映射
                for idx, item in enumerate(data):
                    if 'gloss' in item:
                        self.vocabulary[idx] = item['gloss']
                        
                logger.info(f"Loaded vocabulary with {len(self.vocabulary)} words")
            else:
                logger.warning(f"Vocabulary file not found: {config.VOCABULARY_PATH}")
                # 创建默认词汇表
                for i in range(config.NUM_CLASSES):
                    self.vocabulary[i] = f"sign_{i:04d}"
        except Exception as e:
            logger.error(f"Error loading vocabulary: {e}")
            # 创建默认词汇表
            for i in range(config.NUM_CLASSES):
                self.vocabulary[i] = f"sign_{i:04d}"
    
    def _setup_transforms(self):
        """设置图像预处理变换"""
        self.transforms = transforms.Compose([
            videotransforms.CenterCrop(224)
        ])
    
    def load_model(self, weights_path: str = None):
        """加载I3D模型"""
        try:
            weights_path = weights_path or config.MODEL_WEIGHTS_PATH
            
            if not os.path.exists(weights_path):
                logger.error(f"Model weights not found: {weights_path}")
                raise FileNotFoundError(f"Model weights not found: {weights_path}")
            
            logger.info(f"Loading I3D model from: {weights_path}")
            logger.info(f"Using device: {self.device}")
            
            # 创建模型
            self.model = InceptionI3d(400, in_channels=3)
            self.model.replace_logits(config.NUM_CLASSES)
            
            # 加载权重
            state_dict = torch.load(weights_path, map_location=self.device)
            self.model.load_state_dict(state_dict)
            
            # 移动到设备并设置为评估模式
            self.model.to(self.device)
            if torch.cuda.is_available() and torch.cuda.device_count() > 1:
                self.model = torch.nn.DataParallel(self.model)
            self.model.eval()
            
            logger.info("I3D model loaded successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            traceback.print_exc()
            return False
    
    def preprocess_frames(self, frames: np.ndarray) -> torch.Tensor:
        """预处理视频帧"""
        try:
            # 应用transforms
            if self.transforms:
                frames = self.transforms(frames)
            
            # 转换为tensor格式 (C, T, H, W)
            frames_tensor = torch.from_numpy(frames).permute(3, 0, 1, 2).float()
            
            # 归一化到[-1, 1]
            frames_tensor = (frames_tensor / 255.0) * 2 - 1
            
            # 添加batch维度 (1, C, T, H, W)
            frames_tensor = frames_tensor.unsqueeze(0)
            
            return frames_tensor
            
        except Exception as e:
            logger.error(f"Error preprocessing frames: {e}")
            raise
    
    def predict(self, frames: np.ndarray) -> Dict[str, Any]:
        """使用I3D模型进行预测"""
        if self.model is None:
            raise RuntimeError("Model not loaded. Please load model first.")
        
        try:
            start_time = datetime.now()
            
            # 预处理帧
            frames_tensor = self.preprocess_frames(frames)
            frames_tensor = frames_tensor.to(self.device)
            
            # 模型推理
            with torch.no_grad():
                logits = self.model(frames_tensor)
                
                # 计算预测结果
                predictions = torch.max(logits, dim=2)[0]  # 取时间维度最大值
                probabilities = F.softmax(predictions[0], dim=0)
                
                # 获取top-k预测
                top5_probs, top5_classes = torch.topk(probabilities, 5)
                
                # 构建结果
                predicted_class = top5_classes[0].item()
                confidence = top5_probs[0].item()
                
                # 获取词汇
                predicted_word = self.vocabulary.get(predicted_class, f"unknown_{predicted_class}")
                
                # 替代选项
                alternatives = []
                for i in range(1, min(5, len(top5_classes))):
                    alt_class = top5_classes[i].item()
                    alt_word = self.vocabulary.get(alt_class, f"unknown_{alt_class}")
                    alternatives.append({
                        'text': alt_word,
                        'confidence': top5_probs[i].item(),
                        'class_id': alt_class
                    })
                
                processing_time = (datetime.now() - start_time).total_seconds() * 1000
                
                result = {
                    'text': predicted_word,
                    'confidence': float(confidence),
                    'class_id': predicted_class,
                    'alternatives': alternatives,
                    'processing_time': processing_time,
                    'model': 'I3D-WLASL',
                    'timestamp': datetime.now().isoformat()
                }
                
                logger.info(f"Prediction: {predicted_word} (confidence: {confidence:.3f}, time: {processing_time:.1f}ms)")
                return result
                
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            traceback.print_exc()
            raise

# 全局模型实例
i3d_model = I3DModel()

class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_data: Dict[WebSocket, Dict] = {}
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        self.connection_data[websocket] = {
            'connected_at': datetime.now(),
            'frame_buffer': [],
            'request_count': 0
        }
        logger.info(f"New connection established. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.connection_data:
            del self.connection_data[websocket]
        logger.info(f"Connection closed. Total connections: {len(self.active_connections)}")
    
    async def send_message(self, websocket: WebSocket, message: dict):
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Error sending message: {e}")
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await self.send_message(connection, message)

manager = ConnectionManager()

def decode_base64_frames(base64_data: str) -> np.ndarray:
    """解码base64编码的视频帧数据"""
    try:
        # 解码base64
        frame_data = base64.b64decode(base64_data)
        
        # 将bytes转换为numpy数组
        frame_array = np.frombuffer(frame_data, dtype=np.float32)
        
        # 重塑为正确的形状 (T, H, W, C)
        expected_size = config.FRAME_BUFFER_SIZE * config.TARGET_HEIGHT * config.TARGET_WIDTH * 3
        if frame_array.size != expected_size:
            logger.error(f"Frame data size mismatch: expected {expected_size}, got {frame_array.size}")
            return None
        
        frames = frame_array.reshape(config.FRAME_BUFFER_SIZE, config.TARGET_HEIGHT, config.TARGET_WIDTH, 3)
        
        # 反归一化 (从[-1,1]到[0,255])
        frames = ((frames + 1) / 2 * 255).astype(np.uint8)
        
        return frames
        
    except Exception as e:
        logger.error(f"Error decoding frames: {e}")
        return None

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "I3D Sign Language Translation API",
        "version": "1.0.0",
        "status": "running",
        "model_loaded": i3d_model.model is not None,
        "device": config.DEVICE,
        "vocabulary_size": len(i3d_model.vocabulary)
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": i3d_model.model is not None,
        "active_connections": len(manager.active_connections),
        "device": config.DEVICE,
        "gpu_available": torch.cuda.is_available()
    }

@app.post("/predict")
async def predict_endpoint(data: dict):
    """HTTP预测接口"""
    try:
        if 'sequenceData' not in data:
            raise HTTPException(status_code=400, detail="Missing sequenceData")
        
        # 解码帧数据
        frames = decode_base64_frames(data['sequenceData'])
        if frames is None:
            raise HTTPException(status_code=400, detail="Invalid frame data")
        
        # 进行预测
        result = i3d_model.predict(frames)
        
        return {
            "success": True,
            "data": result
        }
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/translate")
async def websocket_translate(websocket: WebSocket):
    """WebSocket翻译接口"""
    await manager.connect(websocket)
    
    try:
        # 发送连接确认
        await manager.send_message(websocket, {
            "type": "connection_established",
            "data": {
                "message": "Connected to I3D Sign Language Translation API",
                "model_loaded": i3d_model.model is not None,
                "vocabulary_size": len(i3d_model.vocabulary),
                "server_time": datetime.now().isoformat()
            }
        })
        
        while True:
            # 接收消息
            data = await websocket.receive_text()
            message = json.loads(data)
            
            connection_data = manager.connection_data[websocket]
            connection_data['request_count'] += 1
            
            message_type = message.get('type', '')
            
            if message_type == 'ping':
                # 心跳检测
                await manager.send_message(websocket, {
                    "type": "pong",
                    "data": {
                        "timestamp": datetime.now().isoformat(),
                        "original_timestamp": message.get('data', {}).get('timestamp')
                    }
                })
                
            elif message_type == 'translate_request':
                # 翻译请求
                try:
                    request_data = message.get('data', {})
                    sequence_data = request_data.get('sequenceData')
                    
                    if not sequence_data:
                        await manager.send_message(websocket, {
                            "type": "error",
                            "data": {
                                "message": "Missing sequenceData in translate_request",
                                "code": "MISSING_DATA"
                            }
                        })
                        continue
                    
                    # 检查模型是否加载
                    if i3d_model.model is None:
                        await manager.send_message(websocket, {
                            "type": "error",
                            "data": {
                                "message": "I3D model not loaded. Please check server configuration.",
                                "code": "MODEL_NOT_LOADED"
                            }
                        })
                        continue
                    
                    # 解码帧数据
                    frames = decode_base64_frames(sequence_data)
                    if frames is None:
                        await manager.send_message(websocket, {
                            "type": "error",
                            "data": {
                                "message": "Invalid frame data format",
                                "code": "INVALID_FRAME_DATA"
                            }
                        })
                        continue
                    
                    # 进行预测
                    result = i3d_model.predict(frames)
                    
                    # 发送结果
                    await manager.send_message(websocket, {
                        "type": "translation_result",
                        "data": {
                            "id": request_data.get('id', str(datetime.now().timestamp())),
                            **result
                        }
                    })
                    
                except Exception as e:
                    logger.error(f"Translation error: {e}")
                    await manager.send_message(websocket, {
                        "type": "error",
                        "data": {
                            "message": f"Translation failed: {str(e)}",
                            "code": "TRANSLATION_ERROR"
                        }
                    })
            
            else:
                # 未知消息类型
                await manager.send_message(websocket, {
                    "type": "error",
                    "data": {
                        "message": f"Unknown message type: {message_type}",
                        "code": "UNKNOWN_MESSAGE_TYPE"
                    }
                })
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

def initialize_model():
    """初始化模型"""
    logger.info("Initializing I3D model...")
    
    if not os.path.exists(config.MODEL_WEIGHTS_PATH):
        logger.warning(f"Model weights not found at: {config.MODEL_WEIGHTS_PATH}")
        logger.warning("Server will start without loaded model. Predictions will fail until model is loaded.")
        return False
    
    success = i3d_model.load_model()
    if success:
        logger.info("Model initialization completed successfully!")
    else:
        logger.error("Model initialization failed!")
    
    return success

if __name__ == "__main__":
    # 初始化模型
    initialize_model()
    
    # 启动服务器
    logger.info(f"Starting I3D Sign Language Translation API Server...")
    logger.info(f"Device: {config.DEVICE}")
    logger.info(f"Model classes: {config.NUM_CLASSES}")
    logger.info(f"Vocabulary size: {len(i3d_model.vocabulary)}")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8080,
        log_level="info",
        access_log=True
    )