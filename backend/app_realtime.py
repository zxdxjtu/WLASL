#!/usr/bin/env python3
"""
Real-time I3D Sign Language Translation API Server
实时I3D手语翻译API服务器

Enhanced version with real-time processing capabilities:
- Continuous recognition
- Sliding window inference
- Prediction smoothing
- Performance optimization
"""

import os
import sys
import json
import asyncio
import base64
import logging
import hashlib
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

# 导入实时引擎
from realtime_engine import (
    RealTimeInferenceEngine, 
    SlidingWindowInference, 
    PredictionSmoother,
    ContinuousRecognition,
    PerformanceMonitor,
    FrameCache,
    compute_frame_hash
)

# 导入视频段落记录器
from video_segment_recorder import init_recorder, get_recorder

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 应用配置
class Config:
    MODEL_WEIGHTS_PATH = os.environ.get('I3D_WEIGHTS_PATH', '../code/I3D/archived/asl2000/FINAL_nslt_2000_iters=5104_top1=32.48_top5=57.31_top10=66.31.pt')
    NUM_CLASSES = int(os.environ.get('NUM_CLASSES', '2000'))
    DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
    MAX_CONNECTIONS = int(os.environ.get('MAX_CONNECTIONS', '20'))
    TARGET_HEIGHT = 224
    TARGET_WIDTH = 224
    VOCABULARY_PATH = os.environ.get('VOCABULARY_PATH', '../code/I3D/preprocess/wlasl_class_list.txt')
    
    # 实时处理配置（优化参数以提高识别频率）
    SLIDING_WINDOW_SIZE = 32
    SLIDING_STRIDE = 2
    SMOOTHING_WINDOW = 3
    CONFIDENCE_THRESHOLD = 0.1  # 降低阈值用于调试测试
    GESTURE_MIN_LENGTH = 2
    PAUSE_THRESHOLD = 0.2
    
    # 视频录制配置
    ENABLE_VIDEO_RECORDING = os.environ.get('ENABLE_VIDEO_RECORDING', 'true').lower() == 'true'
    VIDEO_RECORDING_DIR = os.environ.get('VIDEO_RECORDING_DIR', 'recorded_segments')
    VIDEO_RECORDING_FORMAT = os.environ.get('VIDEO_RECORDING_FORMAT', 'mp4')
    VIDEO_RECORDING_FPS = int(os.environ.get('VIDEO_RECORDING_FPS', '15'))
    VIDEO_RECORDING_CONFIDENCE_THRESHOLD = float(os.environ.get('VIDEO_RECORDING_CONFIDENCE_THRESHOLD', '0.5'))

config = Config()

# 创建FastAPI应用
app = FastAPI(
    title="Real-time I3D Sign Language Translation API",
    description="Real-time sign language translation using I3D model with continuous recognition",
    version="2.0.0"
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class EnhancedI3DModel:
    """增强的I3D模型类，支持实时处理"""
    
    def __init__(self):
        self.model = None
        self.device = torch.device(config.DEVICE)
        self.vocabulary = {}
        self.transforms = None
        self.realtime_engines = {}  # 每个连接一个引擎实例
        self.frame_cache = FrameCache(max_size=1000, ttl_seconds=30)
        self._load_vocabulary()
        self._setup_transforms()
        
    def _load_vocabulary(self):
        """加载词汇表"""
        try:
            if os.path.exists(config.VOCABULARY_PATH):
                with open(config.VOCABULARY_PATH, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    
                for line in lines:
                    parts = line.strip().split('\t')
                    if len(parts) >= 2:
                        class_id = int(parts[0])
                        word = parts[1]
                        self.vocabulary[class_id] = word
                        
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
    
    def create_realtime_engine(self, connection_id: str) -> RealTimeInferenceEngine:
        """为连接创建实时推理引擎"""
        if self.model is None:
            raise RuntimeError("Model not loaded")
        
        engine = RealTimeInferenceEngine(
            model=self.model,
            vocabulary=self.vocabulary,
            device=self.device,
            connection_id=connection_id,
            enable_video_recording=config.ENABLE_VIDEO_RECORDING
        )
        
        self.realtime_engines[connection_id] = engine
        logger.info(f"Created real-time engine for connection: {connection_id} (video_recording={config.ENABLE_VIDEO_RECORDING})")
        return engine
    
    def get_realtime_engine(self, connection_id: str) -> Optional[RealTimeInferenceEngine]:
        """获取连接的实时推理引擎"""
        return self.realtime_engines.get(connection_id)
    
    def remove_realtime_engine(self, connection_id: str):
        """移除连接的实时推理引擎"""
        if connection_id in self.realtime_engines:
            # 清理引擎资源（包括视频录制）
            engine = self.realtime_engines[connection_id]
            engine.cleanup()
            del self.realtime_engines[connection_id]
            logger.info(f"Removed real-time engine for connection: {connection_id}")
    
    def preprocess_frame(self, frame_data: str) -> Optional[np.ndarray]:
        """预处理单帧数据"""
        try:
            # 解码base64图像
            image_data = base64.b64decode(frame_data.split(',')[1] if ',' in frame_data else frame_data)
            image_array = np.frombuffer(image_data, dtype=np.uint8)
            frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
            
            if frame is None:
                return None
            
            # 调整大小
            frame = cv2.resize(frame, (config.TARGET_WIDTH, config.TARGET_HEIGHT))
            
            # BGR转RGB
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            return frame
            
        except Exception as e:
            logger.error(f"Error preprocessing frame: {e}")
            return None

# 全局模型实例
i3d_model = EnhancedI3DModel()

class RealtimeConnectionManager:
    """实时连接管理器"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_data: Dict[str, Dict] = {}
    
    def generate_connection_id(self, websocket: WebSocket) -> str:
        """生成连接ID"""
        return f"conn_{id(websocket)}_{datetime.now().timestamp()}"
    
    async def connect(self, websocket: WebSocket) -> str:
        """建立连接"""
        await websocket.accept()
        connection_id = self.generate_connection_id(websocket)
        
        self.active_connections[connection_id] = websocket
        self.connection_data[connection_id] = {
            'connected_at': datetime.now(),
            'frame_count': 0,
            'last_frame_time': None,
            'engine': None
        }
        
        # 创建实时推理引擎
        try:
            engine = i3d_model.create_realtime_engine(connection_id)
            self.connection_data[connection_id]['engine'] = engine
        except Exception as e:
            logger.error(f"Failed to create real-time engine: {e}")
        
        logger.info(f"New real-time connection: {connection_id}. Total: {len(self.active_connections)}")
        return connection_id
    
    def disconnect(self, connection_id: str):
        """断开连接"""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        if connection_id in self.connection_data:
            del self.connection_data[connection_id]
        
        # 移除实时推理引擎
        i3d_model.remove_realtime_engine(connection_id)
        
        logger.info(f"Connection closed: {connection_id}. Total: {len(self.active_connections)}")
    
    async def send_message(self, connection_id: str, message: dict):
        """发送消息"""
        try:
            if connection_id in self.active_connections:
                websocket = self.active_connections[connection_id]
                await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Error sending message to {connection_id}: {e}")
            # 连接可能已断开，清理资源
            self.disconnect(connection_id)

manager = RealtimeConnectionManager()

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "Real-time I3D Sign Language Translation API",
        "version": "2.0.0",
        "status": "running",
        "model_loaded": i3d_model.model is not None,
        "device": config.DEVICE,
        "vocabulary_size": len(i3d_model.vocabulary),
        "active_engines": len(i3d_model.realtime_engines),
        "features": [
            "continuous_recognition",
            "sliding_window_inference", 
            "prediction_smoothing",
            "performance_monitoring"
        ]
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": i3d_model.model is not None,
        "active_connections": len(manager.active_connections),
        "active_engines": len(i3d_model.realtime_engines),
        "device": config.DEVICE,
        "gpu_available": torch.cuda.is_available(),
        "memory_usage": {
            "cache_size": len(i3d_model.frame_cache.cache),
            "vocabulary_size": len(i3d_model.vocabulary)
        }
    }

@app.get("/stats")
async def get_stats():
    """获取系统统计信息"""
    # 获取视频录制统计
    video_stats = {}
    if config.ENABLE_VIDEO_RECORDING:
        try:
            recorder = get_recorder()
            video_stats = recorder.get_stats()
        except Exception as e:
            logger.error(f"Error getting video stats: {e}")
            video_stats = {"error": str(e)}
    
    stats = {
        "system": {
            "active_connections": len(manager.active_connections),
            "active_engines": len(i3d_model.realtime_engines),
            "model_loaded": i3d_model.model is not None,
            "device": config.DEVICE,
            "vocabulary_size": len(i3d_model.vocabulary),
            "video_recording_enabled": config.ENABLE_VIDEO_RECORDING
        },
        "video_recording": video_stats,
        "engines": {}
    }
    
    # 收集每个引擎的性能统计
    for conn_id, engine in i3d_model.realtime_engines.items():
        engine_stats = engine.get_performance_stats()
        if config.ENABLE_VIDEO_RECORDING:
            engine_stats.update(engine.get_video_recording_stats())
        stats["engines"][conn_id] = engine_stats
    
    return stats

@app.get("/video-segments/search")
async def search_video_segments(
    text_filter: Optional[str] = None,
    confidence_min: Optional[float] = None,
    confidence_max: Optional[float] = None,
    limit: int = 50
):
    """搜索视频段落"""
    if not config.ENABLE_VIDEO_RECORDING:
        raise HTTPException(status_code=404, detail="Video recording is disabled")
    
    try:
        recorder = get_recorder()
        segments = recorder.search_segments(
            text_filter=text_filter,
            confidence_min=confidence_min,
            confidence_max=confidence_max,
            limit=limit
        )
        
        return {
            "segments": segments,
            "total_found": len(segments),
            "search_params": {
                "text_filter": text_filter,
                "confidence_min": confidence_min,
                "confidence_max": confidence_max,
                "limit": limit
            }
        }
        
    except Exception as e:
        logger.error(f"Error searching video segments: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/video-segments/stats")
async def get_video_segments_stats():
    """获取视频段落统计信息"""
    if not config.ENABLE_VIDEO_RECORDING:
        raise HTTPException(status_code=404, detail="Video recording is disabled")
    
    try:
        recorder = get_recorder()
        stats = recorder.get_stats()
        
        return {
            "recording_stats": stats,
            "config": {
                "recording_dir": config.VIDEO_RECORDING_DIR,
                "video_format": config.VIDEO_RECORDING_FORMAT,
                "video_fps": config.VIDEO_RECORDING_FPS,
                "confidence_threshold": config.VIDEO_RECORDING_CONFIDENCE_THRESHOLD
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting video segments stats: {e}")
        raise HTTPException(status_code=500, detail=f"Stats retrieval failed: {str(e)}")

@app.websocket("/ws/realtime")
async def websocket_realtime(websocket: WebSocket):
    """实时WebSocket翻译接口"""
    connection_id = await manager.connect(websocket)
    
    try:
        # 发送连接确认
        await manager.send_message(connection_id, {
            "type": "connection_established",
            "data": {
                "connection_id": connection_id,
                "message": "Connected to Real-time I3D Sign Language Translation API",
                "model_loaded": i3d_model.model is not None,
                "vocabulary_size": len(i3d_model.vocabulary),
                "server_time": datetime.now().isoformat(),
                "features": {
                    "continuous_recognition": True,
                    "sliding_window": True,
                    "prediction_smoothing": True,
                    "sentence_building": True
                }
            }
        })
        
        while True:
            # 接收消息
            data = await websocket.receive_text()
            message = json.loads(data)
            
            connection_data = manager.connection_data[connection_id]
            message_type = message.get('type', '')
            
            # 调试日志：记录收到的消息类型
            logger.info(f"[DEBUG] Received message from {connection_id}: type={message_type}, data_size={len(str(message))}")
            
            if message_type == 'ping':
                # 心跳检测
                await manager.send_message(connection_id, {
                    "type": "pong",
                    "data": {
                        "timestamp": datetime.now().isoformat(),
                        "connection_id": connection_id,
                        "original_timestamp": message.get('data', {}).get('timestamp')
                    }
                })
                
            elif message_type == 'frame':
                # 实时帧处理
                logger.info(f"[DEBUG] Processing frame from {connection_id}")
                try:
                    frame_data = message.get('data', {}).get('frame')
                    if not frame_data:
                        logger.warning(f"[DEBUG] Missing frame data from {connection_id}")
                        await manager.send_message(connection_id, {
                            "type": "error",
                            "data": {
                                "message": "Missing frame data",
                                "code": "MISSING_FRAME_DATA"
                            }
                        })
                        continue
                    
                    logger.info(f"[DEBUG] Frame data received, size: {len(frame_data) if frame_data else 0} chars")
                    
                    # 获取实时推理引擎
                    engine = connection_data.get('engine')
                    if not engine:
                        logger.warning(f"[DEBUG] Engine not available for {connection_id}")
                        await manager.send_message(connection_id, {
                            "type": "error",
                            "data": {
                                "message": "Real-time engine not available",
                                "code": "ENGINE_NOT_AVAILABLE"
                            }
                        })
                        continue
                    
                    logger.info(f"[DEBUG] Engine found, preprocessing frame...")
                    
                    # 预处理帧
                    frame = i3d_model.preprocess_frame(frame_data)
                    if frame is None:
                        logger.warning(f"[DEBUG] Frame preprocessing failed for {connection_id}")
                        await manager.send_message(connection_id, {
                            "type": "error",
                            "data": {
                                "message": "Frame preprocessing failed",
                                "code": "FRAME_PREPROCESSING_ERROR"
                            }
                        })
                        continue
                    
                    logger.info(f"[DEBUG] Frame preprocessed successfully, shape: {frame.shape}")
                    
                    # 异步处理帧
                    logger.info(f"[DEBUG] Starting async frame processing...")
                    result = await engine.process_frame_async(frame)
                    logger.info(f"[DEBUG] Frame processing completed, result: {result is not None}")
                    
                    if result:
                        logger.info(f"[DEBUG] Sending result to client: {result.get('type', 'unknown')}")
                        await manager.send_message(connection_id, {
                            "type": "recognition_result",
                            "data": {
                                "connection_id": connection_id,
                                **result
                            }
                        })
                    else:
                        logger.info(f"[DEBUG] No result to send (early exit from sliding window)")
                        # Send a status update so client knows frame was received
                        await manager.send_message(connection_id, {
                            "type": "frame_received",
                            "data": {
                                "connection_id": connection_id,
                                "message": "Frame received, waiting for more frames",
                                "timestamp": datetime.now().isoformat()
                            }
                        })
                    
                    # 更新连接统计
                    connection_data['frame_count'] += 1
                    connection_data['last_frame_time'] = datetime.now()
                    
                except Exception as e:
                    logger.error(f"Frame processing error for {connection_id}: {e}")
                    import traceback
                    traceback.print_exc()
                    await manager.send_message(connection_id, {
                        "type": "error",
                        "data": {
                            "message": f"Frame processing failed: {str(e)}",
                            "code": "FRAME_PROCESSING_ERROR"
                        }
                    })
            
            elif message_type == 'reset_session':
                # 重置会话
                engine = connection_data.get('engine')
                if engine:
                    engine.reset_session()
                    await manager.send_message(connection_id, {
                        "type": "session_reset",
                        "data": {
                            "message": "Session reset successfully",
                            "timestamp": datetime.now().isoformat()
                        }
                    })
            
            elif message_type == 'get_stats':
                # 获取统计信息
                engine = connection_data.get('engine')
                stats = engine.get_performance_stats() if engine else {}
                
                await manager.send_message(connection_id, {
                    "type": "stats",
                    "data": {
                        "connection_stats": {
                            "frame_count": connection_data['frame_count'],
                            "connected_duration": (datetime.now() - connection_data['connected_at']).total_seconds()
                        },
                        "performance_stats": stats,
                        "current_sentence": engine.get_current_sentence() if engine else ""
                    }
                })
            
            else:
                # 未知消息类型
                await manager.send_message(connection_id, {
                    "type": "error",
                    "data": {
                        "message": f"Unknown message type: {message_type}",
                        "code": "UNKNOWN_MESSAGE_TYPE"
                    }
                })
                
    except WebSocketDisconnect:
        manager.disconnect(connection_id)
    except Exception as e:
        logger.error(f"WebSocket error for {connection_id}: {e}")
        manager.disconnect(connection_id)

def initialize_model():
    """初始化模型"""
    logger.info("Initializing enhanced I3D model...")
    
    # 初始化视频录制器
    if config.ENABLE_VIDEO_RECORDING:
        try:
            init_recorder(
                output_dir=config.VIDEO_RECORDING_DIR,
                video_fps=config.VIDEO_RECORDING_FPS,
                video_format=config.VIDEO_RECORDING_FORMAT,
                enable_recording=True
            )
            logger.info(f"Video recording initialized: {config.VIDEO_RECORDING_DIR}")
        except Exception as e:
            logger.error(f"Failed to initialize video recording: {e}")
            logger.warning("Video recording will be disabled")
            config.ENABLE_VIDEO_RECORDING = False
    else:
        logger.info("Video recording is disabled")
    
    if not os.path.exists(config.MODEL_WEIGHTS_PATH):
        logger.warning(f"Model weights not found at: {config.MODEL_WEIGHTS_PATH}")
        logger.warning("Server will start without loaded model. Real-time recognition will not work.")
        return False
    
    success = i3d_model.load_model()
    if success:
        logger.info("Enhanced I3D model initialization completed successfully!")
        logger.info(f"Vocabulary loaded: {len(i3d_model.vocabulary)} words")
        logger.info(f"Device: {config.DEVICE}")
        logger.info("Real-time features enabled:")
        logger.info(f"  - Sliding window size: {config.SLIDING_WINDOW_SIZE}")
        logger.info(f"  - Stride: {config.SLIDING_STRIDE}")
        logger.info(f"  - Smoothing window: {config.SMOOTHING_WINDOW}")
        logger.info(f"  - Confidence threshold: {config.CONFIDENCE_THRESHOLD}")
    else:
        logger.error("Enhanced I3D model initialization failed!")
    
    return success

if __name__ == "__main__":
    # 初始化模型
    initialize_model()
    
    # 启动服务器
    logger.info("Starting Real-time I3D Sign Language Translation API Server...")
    logger.info(f"Device: {config.DEVICE}")
    logger.info(f"Model classes: {config.NUM_CLASSES}")
    logger.info(f"Max connections: {config.MAX_CONNECTIONS}")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8080,
        log_level="info",
        access_log=True
    )