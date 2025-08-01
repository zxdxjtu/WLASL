#!/usr/bin/env python3
"""
Video Segment Manager
视频段落管理工具

用于查看、搜索和管理录制的手语识别视频段落
"""

import os
import sys
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from video_segment_recorder import VideoSegmentRecorder, get_recorder

class VideoSegmentManager:
    """视频段落管理器"""
    
    def __init__(self, recording_dir: str = "recorded_segments"):
        self.recording_dir = Path(recording_dir)
        self.video_dir = self.recording_dir / "videos"
        self.logs_dir = self.recording_dir / "logs"
        
        if not self.recording_dir.exists():
            print(f"Recording directory not found: {recording_dir}")
            print("Please run the server first to create recordings.")
            sys.exit(1)
    
    def list_segments(self, limit: int = 20, sort_by: str = "timestamp") -> List[Dict[str, Any]]:
        """列出视频段落"""
        segments = []
        
        # 遍历所有日志文件
        for log_file in self.logs_dir.glob("recognition_log_*.jsonl"):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            entry = json.loads(line.strip())
                            segments.append(entry)
                        except json.JSONDecodeError:
                            continue
            except Exception as e:
                print(f"Error reading log file {log_file}: {e}")
        
        # 排序
        if sort_by == "timestamp":
            segments.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        elif sort_by == "confidence":
            segments.sort(key=lambda x: x.get('segment', {}).get('confidence', 0), reverse=True)
        elif sort_by == "text":
            segments.sort(key=lambda x: x.get('segment', {}).get('predicted_text', ''))
        
        return segments[:limit]
    
    def search_segments(self, 
                       text_filter: Optional[str] = None,
                       confidence_min: Optional[float] = None,
                       confidence_max: Optional[float] = None,
                       date_from: Optional[str] = None,
                       date_to: Optional[str] = None,
                       limit: int = 50) -> List[Dict[str, Any]]:
        """搜索视频段落"""
        # 解析日期
        date_from_obj = None
        date_to_obj = None
        
        if date_from:
            try:
                date_from_obj = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
            except:
                try:
                    date_from_obj = datetime.strptime(date_from, '%Y-%m-%d')
                except:
                    print(f"Invalid date format: {date_from}")
                    return []
        
        if date_to:
            try:
                date_to_obj = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
            except:
                try:
                    date_to_obj = datetime.strptime(date_to, '%Y-%m-%d')
                    date_to_obj = date_to_obj.replace(hour=23, minute=59, second=59)
                except:
                    print(f"Invalid date format: {date_to}")
                    return []
        
        # 搜索
        results = []
        for log_file in self.logs_dir.glob("recognition_log_*.jsonl"):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        if len(results) >= limit:
                            break
                        
                        try:
                            entry = json.loads(line.strip())
                            segment = entry.get('segment', {})
                            
                            # 应用过滤器
                            if text_filter and text_filter.lower() not in segment.get('predicted_text', '').lower():
                                continue
                            
                            if confidence_min is not None and segment.get('confidence', 0) < confidence_min:
                                continue
                            
                            if confidence_max is not None and segment.get('confidence', 0) > confidence_max:
                                continue
                            
                            if date_from_obj or date_to_obj:
                                try:
                                    segment_time = datetime.fromisoformat(segment.get('start_time', '').replace('Z', '+00:00'))
                                    if date_from_obj and segment_time < date_from_obj:
                                        continue
                                    if date_to_obj and segment_time > date_to_obj:
                                        continue
                                except:
                                    continue
                            
                            results.append(entry)
                            
                        except json.JSONDecodeError:
                            continue
            except Exception as e:
                print(f"Error reading log file {log_file}: {e}")
        
        return results[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        total_segments = 0
        total_duration = 0.0
        confidence_scores = []
        text_counts = {}
        date_counts = {}
        
        for log_file in self.logs_dir.glob("recognition_log_*.jsonl"):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            entry = json.loads(line.strip())
                            segment = entry.get('segment', {})
                            
                            total_segments += 1
                            total_duration += segment.get('duration', 0)
                            confidence_scores.append(segment.get('confidence', 0))
                            
                            # 统计文本
                            text = segment.get('predicted_text', 'unknown')
                            text_counts[text] = text_counts.get(text, 0) + 1
                            
                            # 统计日期
                            try:
                                date_str = segment.get('start_time', '')[:10]  # YYYY-MM-DD
                                date_counts[date_str] = date_counts.get(date_str, 0) + 1
                            except:
                                pass
                                
                        except json.JSONDecodeError:
                            continue
            except Exception as e:
                print(f"Error reading log file {log_file}: {e}")
        
        # 计算统计
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
        most_common_texts = sorted(text_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            'total_segments': total_segments,
            'total_duration': total_duration,
            'average_confidence': avg_confidence,
            'most_common_texts': most_common_texts,
            'segments_by_date': sorted(date_counts.items()),
            'video_files_count': len(list(self.video_dir.glob("*.mp4"))),
            'log_files_count': len(list(self.logs_dir.glob("recognition_log_*.jsonl")))
        }
    
    def display_segment(self, segment_entry: Dict[str, Any]):
        """显示单个段落信息"""
        segment = segment_entry.get('segment', {})
        
        print(f"Segment ID: {segment.get('segment_id', 'N/A')}")
        print(f"Connection: {segment.get('connection_id', 'N/A')}")
        print(f"Text: {segment.get('predicted_text', 'N/A')}")
        print(f"Class ID: {segment.get('predicted_class', 'N/A')}")
        print(f"Confidence: {segment.get('confidence', 0):.3f}")
        print(f"Duration: {segment.get('duration', 0):.2f}s")
        print(f"Frame Count: {segment.get('frame_count', 0)}")
        print(f"Start Time: {segment.get('start_time', 'N/A')}")
        print(f"Video Path: {segment.get('video_path', 'N/A')}")
        
        # 检查视频文件是否存在
        video_path = segment.get('video_path', '')
        if video_path and os.path.exists(video_path):
            file_size = os.path.getsize(video_path) / (1024 * 1024)  # MB
            print(f"Video File Size: {file_size:.2f} MB")
        else:
            print("Video File: NOT FOUND")
        
        metadata = segment.get('metadata', {})
        if metadata:
            print("Metadata:")
            for key, value in metadata.items():
                print(f"  {key}: {value}")
        
        print("-" * 50)
    
    def cleanup_old_segments(self, days_old: int = 30, dry_run: bool = True):
        """清理旧的视频段落"""
        cutoff_date = datetime.now() - timedelta(days=days_old)
        segments_to_delete = []
        
        print(f"Looking for segments older than {days_old} days (before {cutoff_date.strftime('%Y-%m-%d')})")
        
        for log_file in self.logs_dir.glob("recognition_log_*.jsonl"):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            entry = json.loads(line.strip())
                            segment = entry.get('segment', {})
                            
                            start_time_str = segment.get('start_time', '')
                            if start_time_str:
                                start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
                                if start_time < cutoff_date:
                                    segments_to_delete.append(entry)
                                    
                        except (json.JSONDecodeError, ValueError):
                            continue
            except Exception as e:
                print(f"Error reading log file {log_file}: {e}")
        
        print(f"Found {len(segments_to_delete)} segments to delete")
        
        if not segments_to_delete:
            print("No old segments found.")
            return
        
        if dry_run:
            print("DRY RUN - would delete:")
            for entry in segments_to_delete[:10]:  # Show first 10
                segment = entry.get('segment', {})
                print(f"  {segment.get('segment_id', 'N/A')} - {segment.get('predicted_text', 'N/A')} - {segment.get('start_time', 'N/A')}")
            if len(segments_to_delete) > 10:
                print(f"  ... and {len(segments_to_delete) - 10} more")
            print("Run with --execute to actually delete these segments")
        else:
            deleted_count = 0
            for entry in segments_to_delete:
                segment = entry.get('segment', {})
                video_path = segment.get('video_path', '')
                
                if video_path and os.path.exists(video_path):
                    try:
                        os.remove(video_path)
                        deleted_count += 1
                        print(f"Deleted: {video_path}")
                    except Exception as e:
                        print(f"Error deleting {video_path}: {e}")
            
            print(f"Deleted {deleted_count} video files")

def main():
    parser = argparse.ArgumentParser(description='Video Segment Manager')
    parser.add_argument('--recording-dir', default='recorded_segments', help='Recording directory path')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List video segments')
    list_parser.add_argument('--limit', type=int, default=20, help='Number of segments to show')
    list_parser.add_argument('--sort', choices=['timestamp', 'confidence', 'text'], default='timestamp', help='Sort by')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search video segments')
    search_parser.add_argument('--text', help='Filter by text content')
    search_parser.add_argument('--confidence-min', type=float, help='Minimum confidence')
    search_parser.add_argument('--confidence-max', type=float, help='Maximum confidence')
    search_parser.add_argument('--date-from', help='Start date (YYYY-MM-DD or ISO format)')
    search_parser.add_argument('--date-to', help='End date (YYYY-MM-DD or ISO format)')
    search_parser.add_argument('--limit', type=int, default=50, help='Number of results')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show statistics')
    
    # Cleanup command
    cleanup_parser = subparsers.add_parser('cleanup', help='Clean up old segments')
    cleanup_parser.add_argument('--days', type=int, default=30, help='Delete segments older than N days')
    cleanup_parser.add_argument('--execute', action='store_true', help='Actually delete files (default is dry run)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    manager = VideoSegmentManager(args.recording_dir)
    
    if args.command == 'list':
        segments = manager.list_segments(limit=args.limit, sort_by=args.sort)
        print(f"Found {len(segments)} segments (sorted by {args.sort}):\n")
        
        for entry in segments:
            manager.display_segment(entry)
    
    elif args.command == 'search':
        segments = manager.search_segments(
            text_filter=args.text,
            confidence_min=args.confidence_min,
            confidence_max=args.confidence_max,
            date_from=args.date_from,
            date_to=args.date_to,
            limit=args.limit
        )
        
        print(f"Found {len(segments)} matching segments:\n")
        for entry in segments:
            manager.display_segment(entry)
    
    elif args.command == 'stats':
        stats = manager.get_stats()
        
        print("=== Video Segment Statistics ===")
        print(f"Total Segments: {stats['total_segments']}")
        print(f"Total Duration: {stats['total_duration']:.2f} seconds")
        print(f"Average Confidence: {stats['average_confidence']:.3f}")
        print(f"Video Files: {stats['video_files_count']}")
        print(f"Log Files: {stats['log_files_count']}")
        
        print("\nMost Common Recognized Texts:")
        for text, count in stats['most_common_texts']:
            print(f"  {text}: {count} times")
        
        print("\nSegments by Date:")
        for date, count in stats['segments_by_date'][-10:]:  # Last 10 days
            print(f"  {date}: {count} segments")
    
    elif args.command == 'cleanup':
        manager.cleanup_old_segments(days_old=args.days, dry_run=not args.execute)


if __name__ == '__main__':
    main()