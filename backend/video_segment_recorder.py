#!/usr/bin/env python3
"""
Video Segment Recorder for Sign Language Recognition
手语识别视频段落记录器

用于记录每次识别过程中的视频段落，便于问题排查和数据分析
"""

import os
import cv2
import json
import logging
import threading
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from collections import deque
import numpy as np
from dataclasses import dataclass, asdict
import uuid

logger = logging.getLogger(__name__)

@dataclass
class GestureSegment:
    """手势段落数据结构"""
    segment_id: str
    connection_id: str
    start_time: datetime
    end_time: datetime
    duration: float
    predicted_class: int
    predicted_text: str
    confidence: float
    frame_count: int
    video_path: str
    metadata: Dict[str, Any]

class VideoSegmentRecorder:
    """视频段落记录器"""
    
    def __init__(self, 
                 output_dir: str = "recorded_segments",
                 max_buffer_frames: int = 64,
                 video_fps: int = 15,
                 video_format: str = 'mp4',
                 enable_recording: bool = True):
        """
        初始化视频段落记录器
        
        Args:
            output_dir: 输出目录
            max_buffer_frames: 最大缓存帧数
            video_fps: 视频帧率
            video_format: 视频格式
            enable_recording: 是否启用录制
        """
        self.output_dir = output_dir
        self.max_buffer_frames = max_buffer_frames
        self.video_fps = video_fps
        self.video_format = video_format
        self.enable_recording = enable_recording
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, "videos"), exist_ok=True)
        os.makedirs(os.path.join(output_dir, "logs"), exist_ok=True)
        
        # 每个连接的帧缓存
        self.frame_buffers = {}  # connection_id -> deque of frames
        self.recording_states = {}  # connection_id -> bool
        self.segment_metadata = {}  # connection_id -> current segment metadata
        
        # 线程锁
        self.lock = threading.Lock()
        
        # 日志文件
        self.log_file = os.path.join(output_dir, "logs", f"recognition_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl")
        
        # 统计信息
        self.stats = {
            'total_segments': 0,
            'total_frames_recorded': 0,
            'total_recording_time': 0.0
        }
        
        logger.info(f"VideoSegmentRecorder initialized: output_dir={output_dir}, enable_recording={enable_recording}")
    
    def initialize_connection(self, connection_id: str):
        """初始化连接的缓存"""
        with self.lock:
            if connection_id not in self.frame_buffers:
                self.frame_buffers[connection_id] = deque(maxlen=self.max_buffer_frames)
                self.recording_states[connection_id] = False
                self.segment_metadata[connection_id] = {}
                logger.info(f"Initialized frame buffer for connection: {connection_id}")
    
    def cleanup_connection(self, connection_id: str):
        """清理连接的资源"""
        with self.lock:
            # 如果正在录制，先结束录制
            if self.recording_states.get(connection_id, False):
                self._end_recording_internal(connection_id, forced=True)
            
            # 清理缓存
            if connection_id in self.frame_buffers:
                del self.frame_buffers[connection_id]
            if connection_id in self.recording_states:
                del self.recording_states[connection_id]
            if connection_id in self.segment_metadata:
                del self.segment_metadata[connection_id]
                
            logger.info(f"Cleaned up resources for connection: {connection_id}")
    
    def add_frame(self, connection_id: str, frame: np.ndarray, timestamp: Optional[datetime] = None):
        """
        添加帧到缓存
        
        Args:
            connection_id: 连接ID
            frame: 视频帧 (H, W, C)
            timestamp: 时间戳
        """
        if not self.enable_recording:
            return
        
        if timestamp is None:
            timestamp = datetime.now()
        
        with self.lock:
            if connection_id not in self.frame_buffers:
                self.initialize_connection(connection_id)
            
            # 确保帧格式正确 (H, W, 3)
            if len(frame.shape) == 3 and frame.shape[2] == 3:
                # 添加时间戳到帧数据
                frame_data = {
                    'frame': frame.copy(),
                    'timestamp': timestamp
                }
                self.frame_buffers[connection_id].append(frame_data)
            else:
                logger.warning(f"Invalid frame shape: {frame.shape}, expected (H, W, 3)")
    
    def start_gesture_recording(self, connection_id: str, predicted_class: int, predicted_text: str, confidence: float):
        """
        开始手势录制
        
        Args:
            connection_id: 连接ID
            predicted_class: 预测类别
            predicted_text: 预测文本
            confidence: 置信度
        """
        if not self.enable_recording:
            return
        
        with self.lock:
            if connection_id not in self.frame_buffers:
                self.initialize_connection(connection_id)
            
            # 如果已经在录制中，先结束之前的录制
            if self.recording_states.get(connection_id, False):
                self._end_recording_internal(connection_id, forced=True)
            
            # 开始新的录制
            segment_id = f"{connection_id}_{uuid.uuid4().hex[:8]}"
            start_time = datetime.now()
            
            self.recording_states[connection_id] = True
            self.segment_metadata[connection_id] = {
                'segment_id': segment_id,
                'connection_id': connection_id,
                'start_time': start_time,
                'predicted_class': predicted_class,
                'predicted_text': predicted_text,
                'confidence': confidence,
                'frames_at_start': len(self.frame_buffers[connection_id])
            }
            
            logger.info(f"Started gesture recording: {segment_id}, text='{predicted_text}', confidence={confidence:.3f}")
    
    def end_gesture_recording(self, connection_id: str, final_confidence: Optional[float] = None) -> Optional[GestureSegment]:
        """
        结束手势录制并保存视频
        
        Args:
            connection_id: 连接ID
            final_confidence: 最终置信度
            
        Returns:
            保存的手势段落信息
        """
        if not self.enable_recording:
            return None
        
        with self.lock:
            return self._end_recording_internal(connection_id, final_confidence=final_confidence)
    
    def _end_recording_internal(self, connection_id: str, final_confidence: Optional[float] = None, forced: bool = False) -> Optional[GestureSegment]:
        """内部结束录制方法（已持有锁）"""
        if not self.recording_states.get(connection_id, False):
            return None
        
        metadata = self.segment_metadata.get(connection_id, {})
        if not metadata:
            logger.warning(f"No metadata found for connection: {connection_id}")
            return None
        
        # 更新录制状态
        self.recording_states[connection_id] = False
        end_time = datetime.now()
        duration = (end_time - metadata['start_time']).total_seconds()
        
        # 获取录制期间的帧
        all_frames = list(self.frame_buffers[connection_id])
        frames_at_start = metadata.get('frames_at_start', 0)
        
        # 获取从录制开始到现在的帧（包括开始前的一些帧作为上下文）
        context_frames = max(0, frames_at_start - 10)  # 取开始前10帧作为上下文
        recording_frames = all_frames[context_frames:]
        
        if len(recording_frames) < 5:  # 如果帧太少，不保存
            logger.info(f"Too few frames ({len(recording_frames)}) for segment {metadata['segment_id']}, skipping save")
            return None
        
        # 创建手势段落对象
        segment = GestureSegment(
            segment_id=metadata['segment_id'],
            connection_id=connection_id,
            start_time=metadata['start_time'],
            end_time=end_time,
            duration=duration,
            predicted_class=metadata['predicted_class'],
            predicted_text=metadata['predicted_text'],
            confidence=final_confidence or metadata['confidence'],
            frame_count=len(recording_frames),
            video_path="",  # 稍后填充
            metadata={
                'forced_end': forced,
                'context_frames': min(10, frames_at_start),
                'original_confidence': metadata['confidence'],
                'final_confidence': final_confidence or metadata['confidence']
            }
        )
        
        # 异步保存视频
        threading.Thread(
            target=self._save_video_segment,
            args=(segment, recording_frames),
            daemon=True
        ).start()
        
        # 更新统计
        self.stats['total_segments'] += 1
        self.stats['total_frames_recorded'] += len(recording_frames)
        self.stats['total_recording_time'] += duration
        
        return segment
    
    def _save_video_segment(self, segment: GestureSegment, frames: List[Dict]):
        """保存视频段落到文件"""
        try:
            # 创建视频文件路径
            timestamp_str = segment.start_time.strftime('%Y%m%d_%H%M%S')
            video_filename = f"{segment.segment_id}_{timestamp_str}_{segment.predicted_text}.{self.video_format}"
            video_path = os.path.join(self.output_dir, "videos", video_filename)
            
            # 确保文件名安全
            video_path = self._sanitize_filename(video_path)
            
            if not frames:
                logger.warning(f"No frames to save for segment {segment.segment_id}")
                return
            
            # 获取第一帧来确定视频尺寸
            first_frame = frames[0]['frame']
            height, width = first_frame.shape[:2]
            
            # 创建视频写入器
            fourcc = cv2.VideoWriter_fourcc(*'mp4v') if self.video_format == 'mp4' else cv2.VideoWriter_fourcc(*'XVID')
            video_writer = cv2.VideoWriter(video_path, fourcc, self.video_fps, (width, height))
            
            if not video_writer.isOpened():
                logger.error(f"Failed to create video writer for {video_path}")
                return
            
            # 写入帧
            frames_written = 0
            for frame_data in frames:
                frame = frame_data['frame']
                
                # 确保帧格式正确 (BGR for OpenCV)
                if frame.shape[2] == 3:
                    # 假设输入是RGB，转换为BGR
                    frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                    video_writer.write(frame_bgr)
                    frames_written += 1
            
            video_writer.release()
            
            # 更新段落信息
            segment.video_path = video_path
            
            # 记录到日志
            self._log_segment(segment)
            
            logger.info(f"Saved video segment: {video_path} ({frames_written} frames, {segment.duration:.2f}s)")
            
        except Exception as e:
            logger.error(f"Error saving video segment {segment.segment_id}: {e}")
            import traceback
            traceback.print_exc()
    
    def _sanitize_filename(self, filename: str) -> str:
        """清理文件名，移除不安全字符"""
        import re
        
        # 分离目录和文件名
        directory = os.path.dirname(filename)
        basename = os.path.basename(filename)
        
        # 清理文件名
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', basename)
        sanitized = re.sub(r'[^\w\-_\.]', '_', sanitized)
        
        return os.path.join(directory, sanitized)
    
    def _log_segment(self, segment: GestureSegment):
        """记录段落信息到日志文件"""
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'segment': asdict(segment),
                'segment_start_time': segment.start_time.isoformat(),
                'segment_end_time': segment.end_time.isoformat()
            }
            
            # 写入JSONL格式日志
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
                
        except Exception as e:
            logger.error(f"Error logging segment {segment.segment_id}: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取录制统计信息"""
        with self.lock:
            active_recordings = sum(1 for state in self.recording_states.values() if state)
            return {
                **self.stats,
                'active_recordings': active_recordings,
                'active_connections': len(self.frame_buffers),
                'log_file': self.log_file
            }
    
    def search_segments(self, 
                       text_filter: Optional[str] = None,
                       confidence_min: Optional[float] = None,
                       confidence_max: Optional[float] = None,
                       date_from: Optional[datetime] = None,
                       date_to: Optional[datetime] = None,
                       limit: int = 100) -> List[Dict[str, Any]]:
        """
        搜索视频段落
        
        Args:
            text_filter: 文本过滤器
            confidence_min: 最小置信度
            confidence_max: 最大置信度
            date_from: 开始日期
            date_to: 结束日期
            limit: 最大返回数量
            
        Returns:
            匹配的段落列表
        """
        results = []
        
        try:
            if not os.path.exists(self.log_file):
                return results
            
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if len(results) >= limit:
                        break
                    
                    try:
                        entry = json.loads(line.strip())
                        segment = entry['segment']
                        
                        # 应用过滤器
                        if text_filter and text_filter.lower() not in segment['predicted_text'].lower():
                            continue
                        
                        if confidence_min is not None and segment['confidence'] < confidence_min:
                            continue
                        
                        if confidence_max is not None and segment['confidence'] > confidence_max:
                            continue
                        
                        segment_time = datetime.fromisoformat(segment['start_time'])
                        if date_from and segment_time < date_from:
                            continue
                        
                        if date_to and segment_time > date_to:
                            continue
                        
                        results.append(entry)
                        
                    except json.JSONDecodeError:
                        continue
            
        except Exception as e:
            logger.error(f"Error searching segments: {e}")
        
        return results[:limit]

# 全局录制器实例
_recorder_instance = None

def get_recorder(output_dir: str = "recorded_segments", **kwargs) -> VideoSegmentRecorder:
    """获取全局录制器实例"""
    global _recorder_instance
    if _recorder_instance is None:
        _recorder_instance = VideoSegmentRecorder(output_dir=output_dir, **kwargs)
    return _recorder_instance

def init_recorder(output_dir: str = "recorded_segments", **kwargs) -> VideoSegmentRecorder:
    """初始化录制器"""
    global _recorder_instance
    _recorder_instance = VideoSegmentRecorder(output_dir=output_dir, **kwargs)
    return _recorder_instance