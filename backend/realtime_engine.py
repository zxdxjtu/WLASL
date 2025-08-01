#!/usr/bin/env python3
"""
Real-time Sign Language Recognition Engine
实时手语识别引擎

This module implements advanced real-time processing features:
- Sliding window inference
- Prediction smoothing
- Continuous recognition
- Performance optimization
"""

import asyncio
import threading
import time
from collections import deque
from typing import Dict, List, Optional, Any, Tuple
import logging
from datetime import datetime, timedelta

import numpy as np
import torch
import torch.nn.functional as F
from concurrent.futures import ThreadPoolExecutor

# 导入视频段落记录器
from video_segment_recorder import VideoSegmentRecorder, get_recorder, init_recorder

logger = logging.getLogger(__name__)


class SlidingWindowInference:
    """滑动窗口推理器"""
    
    def __init__(self, window_size: int = 32, stride: int = 2, min_confidence: float = 0.4):
        self.window_size = window_size
        self.stride = stride
        self.min_confidence = min_confidence
        self.frame_buffer = deque(maxlen=window_size)
        self.frame_count = 0
        self.last_inference_time = time.time()
        
    def add_frame(self, frame: np.ndarray) -> bool:
        """添加帧到缓冲区"""
        self.frame_buffer.append(frame)
        self.frame_count += 1
        
        # 检查是否可以进行推理
        buffer_size = len(self.frame_buffer)
        
        # 如果缓冲区还没有足够的帧，进行填充推理
        if buffer_size < self.window_size:
            # 第一帧总是触发推理，之后每stride帧进行一次推理
            should_infer = (self.frame_count == 1) or (self.frame_count % self.stride == 0)
            logger.info(f"[DEBUG] Buffer size {buffer_size} < window_size {self.window_size}, frame_count={self.frame_count}, stride={self.stride}, should_infer={should_infer}")
            return should_infer
        
        # 正常的滑动窗口推理逻辑
        buffer_ready = buffer_size >= self.window_size
        stride_ready = (self.frame_count - self.window_size) % self.stride == 0 if self.frame_count >= self.window_size else False
        result = buffer_ready and (self.frame_count == self.window_size or stride_ready)
        
        logger.info(f"[DEBUG] Normal sliding window: buffer_ready={buffer_ready}, stride_ready={stride_ready}, result={result}")
        return result
    
    def get_frames_for_inference(self) -> Optional[np.ndarray]:
        """获取用于推理的帧序列"""
        buffer_size = len(self.frame_buffer)
        
        if buffer_size == 0:
            return None
        
        # 如果缓冲区不够大，通过重复最后一帧来填充
        if buffer_size < self.window_size:
            frames_list = list(self.frame_buffer)
            last_frame = frames_list[-1]
            
            # 用最后一帧填充到window_size
            while len(frames_list) < self.window_size:
                frames_list.append(last_frame)
            
            logger.info(f"[DEBUG] Padded {buffer_size} frames to {self.window_size} for inference")
            return np.array(frames_list)
        
        # 正常情况：返回完整的窗口
        return np.array(list(self.frame_buffer))
    
    def reset(self):
        """重置缓冲区"""
        self.frame_buffer.clear()
        self.frame_count = 0


class PredictionSmoother:
    """预测结果平滑器"""
    
    def __init__(self, window_size: int = 3, threshold: float = 0.5):
        self.window_size = window_size
        self.threshold = threshold
        self.prediction_history = deque(maxlen=window_size)
        self.class_history = deque(maxlen=window_size)
        
    def add_prediction(self, probabilities: np.ndarray, predicted_class: int) -> Optional[Dict[str, Any]]:
        """添加预测结果并返回平滑后的结果"""
        self.prediction_history.append(probabilities)
        self.class_history.append(predicted_class)
        
        current_history_size = len(self.prediction_history)
        logger.info(f"[DEBUG] PredictionSmoother: history_size={current_history_size}, window_size={self.window_size}")
        
        # 如果历史记录不足，使用可用的预测进行平滑
        if current_history_size == 0:
            return None
        
        # 计算加权平均 - 适应当前历史记录大小
        if current_history_size < self.window_size:
            # 对于不足的历史记录，使用相等权重
            weights = np.ones(current_history_size) / current_history_size
        else:
            # 完整历史记录，使用线性递增权重
            weights = np.linspace(0.1, 1.0, self.window_size)
        
        weighted_probs = np.average(
            list(self.prediction_history), 
            weights=weights, 
            axis=0
        )
        
        # 获取最终预测
        final_class = np.argmax(weighted_probs)
        final_confidence = np.max(weighted_probs)
        
        logger.info(f"[DEBUG] PredictionSmoother: final_class={final_class}, final_confidence={final_confidence:.3f}, threshold={self.threshold}")
        
        # 对于调试，总是返回结果（即使置信度低）
        # 在生产环境中应该使用阈值过滤
        result = {
            'class_id': int(final_class),
            'confidence': float(final_confidence),
            'smoothed_probabilities': weighted_probs.tolist(),
            'debug_mode': True,  # 标记这是调试模式结果
            'passed_threshold': final_confidence > self.threshold
        }
        
        logger.info(f"[DEBUG] PredictionSmoother: returning result (debug mode)")
        return result
    
    def reset(self):
        """重置历史记录"""
        self.prediction_history.clear()
        self.class_history.clear()


class ContinuousRecognition:
    """连续手语识别算法"""
    
    def __init__(self, min_gesture_length: int = 2, pause_threshold: float = 0.2):
        self.min_gesture_length = min_gesture_length
        self.pause_threshold = pause_threshold
        self.current_gesture = []
        self.gesture_start_time = None
        self.last_prediction_time = time.time()
        self.sentence_buffer = deque(maxlen=20)
        
    def process_prediction(self, prediction: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """处理单个预测，检测手势边界"""
        current_time = time.time()
        
        # 检测手势开始（降低门槛，更容易开始识别）
        if not self.current_gesture and prediction['confidence'] > 0.5:
            self.current_gesture = [prediction]
            self.gesture_start_time = current_time
            self.last_prediction_time = current_time
            return None
        
        # 手势进行中
        if self.current_gesture:
            # 检查是否为相同手势（更宽松的条件）
            if (prediction['class_id'] == self.current_gesture[-1]['class_id'] or 
                prediction['confidence'] > 0.6):
                self.current_gesture.append(prediction)
                self.last_prediction_time = current_time
                return None
            
            # 检测手势结束（更敏感的结束条件）
            time_since_last = current_time - self.last_prediction_time
            if (time_since_last > self.pause_threshold or 
                prediction['confidence'] < 0.3):
                
                # 完成当前手势
                completed_gesture = self._finalize_gesture()
                
                # 开始新手势（降低门槛）
                if prediction['confidence'] > 0.4:
                    self.current_gesture = [prediction]
                    self.gesture_start_time = current_time
                else:
                    self.current_gesture = []
                
                self.last_prediction_time = current_time
                return completed_gesture
        
        self.last_prediction_time = current_time
        return None
    
    def _finalize_gesture(self) -> Optional[Dict[str, Any]]:
        """完成手势识别"""
        if len(self.current_gesture) < self.min_gesture_length:
            self.current_gesture = []
            return None
        
        # 计算手势的平均置信度和最频繁的类别
        confidences = [p['confidence'] for p in self.current_gesture]
        class_ids = [p['class_id'] for p in self.current_gesture]
        
        # 找到最频繁的类别
        from collections import Counter
        class_counter = Counter(class_ids)
        most_common_class = class_counter.most_common(1)[0][0]
        
        # 计算该类别的平均置信度
        class_confidences = [c for i, c in enumerate(confidences) 
                           if class_ids[i] == most_common_class]
        avg_confidence = np.mean(class_confidences)
        
        gesture_duration = time.time() - self.gesture_start_time
        
        result = {
            'class_id': most_common_class,
            'confidence': float(avg_confidence),
            'duration': gesture_duration,
            'frame_count': len(self.current_gesture),
            'gesture_type': 'completed'
        }
        
        # 添加到句子缓冲区
        self.sentence_buffer.append(result)
        
        # 清除当前手势
        self.current_gesture = []
        
        return result
    
    def get_sentence(self, vocabulary: Dict[int, str]) -> List[str]:
        """获取当前句子"""
        words = []
        for gesture in self.sentence_buffer:
            class_id = gesture['class_id']
            word = vocabulary.get(class_id, f"unknown_{class_id}")
            words.append(word)
        return words
    
    def reset(self):
        """重置识别状态"""
        self.current_gesture = []
        self.gesture_start_time = None
        self.sentence_buffer.clear()


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        self.inference_times = deque(maxlen=max_history)
        self.frame_times = deque(maxlen=max_history)
        self.accuracy_history = deque(maxlen=max_history)
        self.error_count = 0
        self.total_requests = 0
        self.start_time = time.time()
        
    def record_inference(self, inference_time: float, frame_processing_time: float = 0):
        """记录推理时间"""
        self.inference_times.append(inference_time)
        self.frame_times.append(frame_processing_time)
        self.total_requests += 1
        
    def record_error(self):
        """记录错误"""
        self.error_count += 1
        
    def get_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        if not self.inference_times:
            return {
                'avg_inference_time': 0,
                'fps': 0,
                'error_rate': 0,
                'uptime': time.time() - self.start_time
            }
        
        return {
            'avg_inference_time': np.mean(self.inference_times),
            'p95_inference_time': np.percentile(self.inference_times, 95),
            'p99_inference_time': np.percentile(self.inference_times, 99),
            'fps': len(self.inference_times) / sum(self.inference_times) if sum(self.inference_times) > 0 else 0,
            'error_rate': self.error_count / max(self.total_requests, 1),
            'total_requests': self.total_requests,
            'uptime': time.time() - self.start_time
        }


class RealTimeInferenceEngine:
    """实时推理引擎"""
    
    def __init__(self, model, vocabulary: Dict[int, str], device: torch.device, 
                 connection_id: str = None, enable_video_recording: bool = True):
        self.model = model
        self.vocabulary = vocabulary
        self.device = device
        self.connection_id = connection_id or f"engine_{id(self)}"
        self.enable_video_recording = enable_video_recording
        
        # 初始化组件（优化参数以提高识别频率）
        self.sliding_window = SlidingWindowInference(window_size=32, stride=2)
        self.smoother = PredictionSmoother(window_size=3, threshold=0.1)  # 降低阈值用于调试
        self.continuous_recognizer = ContinuousRecognition()
        self.performance_monitor = PerformanceMonitor()
        
        # 线程池用于异步推理
        self.executor = ThreadPoolExecutor(max_workers=2)
        
        # 状态管理
        self.is_processing = False
        self.last_result = None
        self.current_sentence = []
        
        # 视频录制相关
        self.video_recorder = get_recorder() if enable_video_recording else None
        self.current_gesture_recording = False
        self.gesture_start_confidence = 0.0
        
        # 初始化连接的视频录制
        if self.video_recorder:
            self.video_recorder.initialize_connection(self.connection_id)
            logger.info(f"Video recording enabled for connection: {self.connection_id}")
        
    async def process_frame_async(self, frame: np.ndarray) -> Optional[Dict[str, Any]]:
        """异步处理单帧"""
        start_time = time.time()
        
        try:
            # 添加帧到视频录制器（如果启用）
            if self.video_recorder:
                self.video_recorder.add_frame(self.connection_id, frame, datetime.now())
            
            # 添加帧到滑动窗口
            should_infer = self.sliding_window.add_frame(frame)
            logger.info(f"[DEBUG] Sliding window should_infer: {should_infer}")
            
            if not should_infer:
                logger.info(f"[DEBUG] Early exit: should_infer=False")
                return None
            
            # 获取推理帧序列
            frames_for_inference = self.sliding_window.get_frames_for_inference()
            logger.info(f"[DEBUG] Frames for inference: {frames_for_inference is not None}, shape: {frames_for_inference.shape if frames_for_inference is not None else 'None'}")
            if frames_for_inference is None:
                logger.info(f"[DEBUG] Early exit: frames_for_inference is None")
                return None
            
            # 异步推理
            logger.info(f"[DEBUG] Starting model inference...")
            loop = asyncio.get_event_loop()
            prediction_result = await loop.run_in_executor(
                self.executor, self._run_inference, frames_for_inference
            )
            logger.info(f"[DEBUG] Model inference result: {prediction_result is not None}")
            
            if prediction_result is None:
                logger.info(f"[DEBUG] Early exit: prediction_result is None")
                return None
            
            # 预测平滑
            logger.info(f"[DEBUG] Starting prediction smoothing...")
            smoothed_result = self.smoother.add_prediction(
                prediction_result['probabilities'],
                prediction_result['class_id']
            )
            logger.info(f"[DEBUG] Smoothed result: {smoothed_result is not None}")
            
            if smoothed_result is None:
                logger.info(f"[DEBUG] Early exit: smoothed_result is None")
                return None
            
            # 连续识别
            logger.info(f"[DEBUG] Starting continuous recognition...")
            gesture_result = self.continuous_recognizer.process_prediction(smoothed_result)
            logger.info(f"[DEBUG] Gesture result: {gesture_result is not None}")
            
            # 更新性能监控
            processing_time = time.time() - start_time
            self.performance_monitor.record_inference(processing_time)
            
            # 视频录制逻辑
            current_text = self.vocabulary.get(smoothed_result['class_id'], f"unknown_{smoothed_result['class_id']}")
            current_confidence = smoothed_result['confidence']
            
            # 检查是否应该开始录制（高置信度且不是unknown）
            should_start_recording = (
                self.video_recorder and 
                not self.current_gesture_recording and 
                current_confidence >= 0.5 and 
                not current_text.startswith('unknown')
            )
            
            if should_start_recording:
                self.video_recorder.start_gesture_recording(
                    self.connection_id, 
                    smoothed_result['class_id'], 
                    current_text, 
                    current_confidence
                )
                self.current_gesture_recording = True
                self.gesture_start_confidence = current_confidence
                logger.info(f"Started video recording for gesture: {current_text} (confidence: {current_confidence:.3f})")
            
            # 构建最终结果
            result = {
                'type': 'continuous_recognition',
                'timestamp': datetime.now().isoformat(),
                'processing_time': processing_time * 1000,  # 转换为毫秒
                'current_prediction': {
                    'class_id': smoothed_result['class_id'],
                    'confidence': smoothed_result['confidence'],
                    'text': current_text
                }
            }
            
            # 如果检测到完整手势
            if gesture_result:
                gesture_text = self.vocabulary.get(gesture_result['class_id'], f"unknown_{gesture_result['class_id']}")
                result['completed_gesture'] = {
                    'class_id': gesture_result['class_id'],
                    'confidence': gesture_result['confidence'],
                    'duration': gesture_result['duration'],
                    'text': gesture_text
                }
                
                # 结束视频录制（如果正在录制）
                if self.video_recorder and self.current_gesture_recording:
                    saved_segment = self.video_recorder.end_gesture_recording(
                        self.connection_id, 
                        final_confidence=gesture_result['confidence']
                    )
                    if saved_segment:
                        result['video_segment'] = {
                            'segment_id': saved_segment.segment_id,
                            'video_path': saved_segment.video_path,
                            'duration': saved_segment.duration,
                            'frame_count': saved_segment.frame_count
                        }
                        logger.info(f"Saved video segment: {saved_segment.segment_id} for gesture: {gesture_text}")
                    
                    self.current_gesture_recording = False
                
                # 更新当前句子
                self.current_sentence = self.continuous_recognizer.get_sentence(self.vocabulary)
                result['current_sentence'] = ' '.join(self.current_sentence[-10:])  # 最近10个词
            
            # 添加性能统计
            result['performance'] = self.performance_monitor.get_stats()
            
            self.last_result = result
            logger.info(f"[DEBUG] Returning result with type: {result['type']}")
            return result
            
        except Exception as e:
            logger.error(f"Error in frame processing: {e}")
            import traceback
            traceback.print_exc()
            self.performance_monitor.record_error()
            return {
                'type': 'error',
                'message': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _run_inference(self, frames: np.ndarray) -> Optional[Dict[str, Any]]:
        """运行模型推理（同步方法）"""
        try:
            # 预处理帧
            frames_tensor = self._preprocess_frames(frames)
            
            # 模型推理
            with torch.no_grad():
                logits = self.model(frames_tensor)
                
                # 处理输出
                predictions = torch.max(logits, dim=2)[0]  # 取时间维度最大值
                probabilities = F.softmax(predictions[0], dim=0)
                
                predicted_class = torch.argmax(probabilities).item()
                confidence = torch.max(probabilities).item()
                
                return {
                    'class_id': predicted_class,
                    'confidence': confidence,
                    'probabilities': probabilities.cpu().numpy()
                }
                
        except Exception as e:
            logger.error(f"Inference error: {e}")
            return None
    
    def _preprocess_frames(self, frames: np.ndarray) -> torch.Tensor:
        """预处理帧序列"""
        # 转换为tensor格式 (C, T, H, W)
        frames_tensor = torch.from_numpy(frames).permute(3, 0, 1, 2).float()
        
        # 归一化到[-1, 1]
        frames_tensor = (frames_tensor / 255.0) * 2 - 1
        
        # 添加batch维度 (1, C, T, H, W)
        frames_tensor = frames_tensor.unsqueeze(0)
        
        return frames_tensor.to(self.device)
    
    def reset_session(self):
        """重置会话"""
        # 如果正在录制视频，先结束录制
        if self.video_recorder and self.current_gesture_recording:
            self.video_recorder.end_gesture_recording(self.connection_id, final_confidence=0.0)
            self.current_gesture_recording = False
            logger.info(f"Ended video recording due to session reset for connection: {self.connection_id}")
        
        self.sliding_window.reset()
        self.smoother.reset()
        self.continuous_recognizer.reset()
        self.current_sentence = []
        logger.info("Real-time inference engine session reset")
    
    def cleanup(self):
        """清理资源"""
        # 结束正在进行的录制
        if self.video_recorder and self.current_gesture_recording:
            self.video_recorder.end_gesture_recording(self.connection_id, final_confidence=0.0)
            self.current_gesture_recording = False
        
        # 清理连接的视频录制资源
        if self.video_recorder:
            self.video_recorder.cleanup_connection(self.connection_id)
        
        # 关闭线程池
        if hasattr(self, 'executor'):
            self.executor.shutdown(wait=False)
        
        logger.info(f"Cleaned up real-time inference engine for connection: {self.connection_id}")
    
    def get_video_recording_stats(self) -> Dict[str, Any]:
        """获取视频录制统计信息"""
        if not self.video_recorder:
            return {'recording_enabled': False}
        
        stats = self.video_recorder.get_stats()
        stats['recording_enabled'] = True
        stats['current_recording'] = self.current_gesture_recording
        return stats
    
    def get_current_sentence(self) -> str:
        """获取当前句子"""
        return ' '.join(self.current_sentence)
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        return self.performance_monitor.get_stats()


class FrameCache:
    """帧缓存管理器"""
    
    def __init__(self, max_size: int = 1000, ttl_seconds: int = 30):
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.cache = {}
        self.access_times = {}
        
    def get(self, frame_hash: str) -> Optional[Dict[str, Any]]:
        """获取缓存的推理结果"""
        if frame_hash in self.cache:
            # 检查是否过期
            if time.time() - self.access_times[frame_hash] < self.ttl_seconds:
                self.access_times[frame_hash] = time.time()
                return self.cache[frame_hash]
            else:
                # 删除过期缓存
                del self.cache[frame_hash]
                del self.access_times[frame_hash]
        
        return None
    
    def put(self, frame_hash: str, result: Dict[str, Any]):
        """存储推理结果到缓存"""
        # 如果缓存已满，删除最旧的条目
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
            del self.cache[oldest_key]
            del self.access_times[oldest_key]
        
        self.cache[frame_hash] = result
        self.access_times[frame_hash] = time.time()
    
    def clear(self):
        """清空缓存"""
        self.cache.clear()
        self.access_times.clear()


def compute_frame_hash(frame: np.ndarray) -> str:
    """计算帧的哈希值用于缓存"""
    import hashlib
    return hashlib.md5(frame.tobytes()).hexdigest()