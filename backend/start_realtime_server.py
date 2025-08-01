#!/usr/bin/env python3
"""
Real-time I3D Sign Language Translation Server Launcher
实时I3D手语翻译服务器启动器

This script handles model downloading, environment setup, and real-time server launch.
此脚本处理模型下载、环境设置和实时服务器启动。
"""

import os
import sys
import argparse
import logging
from pathlib import Path

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_dependencies():
    """检查依赖是否安装"""
    try:
        import torch
        import torchvision
        import cv2
        import numpy as np
        import fastapi
        import uvicorn
        import websockets
        logger.info("✅ All dependencies are installed")
        return True
    except ImportError as e:
        logger.error(f"❌ Missing dependency: {e}")
        logger.error("Please install dependencies: pip install -r requirements.txt")
        return False

def check_model_weights(weights_path: str):
    """检查模型权重文件"""
    if os.path.exists(weights_path):
        file_size = os.path.getsize(weights_path) / (1024 * 1024)  # MB
        logger.info(f"✅ Model weights found: {weights_path} ({file_size:.1f} MB)")
        return True
    else:
        logger.warning(f"⚠️  Model weights not found: {weights_path}")
        logger.warning("Server will start without model. Real-time recognition will not work.")
        return False

def check_vocabulary(vocab_path: str):
    """检查词汇表文件"""
    if os.path.exists(vocab_path):
        logger.info(f"✅ Vocabulary found: {vocab_path}")
        return True
    else:
        logger.warning(f"⚠️  Vocabulary not found: {vocab_path}")
        logger.warning("Will use default vocabulary")
        return False

def check_i3d_code():
    """检查I3D代码路径"""
    i3d_path = Path(__file__).parent.parent / "code" / "I3D"
    pytorch_i3d_path = i3d_path / "pytorch_i3d.py"
    videotransforms_path = i3d_path / "videotransforms.py"
    
    if pytorch_i3d_path.exists() and videotransforms_path.exists():
        logger.info(f"✅ I3D code found: {i3d_path}")
        return True
    else:
        logger.error(f"❌ I3D code not found: {pytorch_i3d_path}")
        logger.error("Please ensure the I3D code is in the correct location")
        return False

def setup_environment():
    """设置环境变量"""
    # 设置默认路径
    default_weights = os.path.join(
        os.path.dirname(__file__), 
        "../code/I3D/archived/asl2000/FINAL_nslt_2000_iters=5104_top1=32.48_top5=57.31_top10=66.31.pt"
    )
    if not os.environ.get('I3D_WEIGHTS_PATH'):
        os.environ['I3D_WEIGHTS_PATH'] = default_weights
        logger.info(f"Set I3D_WEIGHTS_PATH to {default_weights}")
    
    default_vocab = os.path.join(
        os.path.dirname(__file__), 
        "../code/I3D/preprocess/wlasl_class_list.txt"
    )
    if not os.environ.get('VOCABULARY_PATH'):
        os.environ['VOCABULARY_PATH'] = default_vocab
        logger.info(f"Set VOCABULARY_PATH to {default_vocab}")
    
    # 设置CUDA设备
    if not os.environ.get('CUDA_VISIBLE_DEVICES'):
        os.environ['CUDA_VISIBLE_DEVICES'] = '0'

def print_server_info():
    """打印服务器信息"""
    import torch
    
    print("\n" + "="*70)
    print("🚀 Real-time I3D Sign Language Translation API Server")
    print("="*70)
    print(f"🔥 PyTorch version: {torch.__version__}")
    print(f"🎯 CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"🎮 GPU: {torch.cuda.get_device_name(0)}")
        print(f"💾 GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    print(f"📂 Model weights: {os.environ.get('I3D_WEIGHTS_PATH')}")
    print(f"📚 Vocabulary: {os.environ.get('VOCABULARY_PATH')}")
    print(f"🌐 Server URL: http://localhost:8080")
    print(f"🔌 WebSocket (Real-time): ws://localhost:8080/ws/realtime")
    print(f"🔌 WebSocket (Legacy): ws://localhost:8080/ws/translate")
    print("")
    print("🎯 Features:")
    print("  • Continuous recognition")
    print("  • Sliding window inference")
    print("  • Prediction smoothing")
    print("  • Performance monitoring")
    print("  • Multi-client support")
    print("="*70)

def test_model_loading():
    """测试模型加载"""
    try:
        logger.info("🧪 Testing model loading...")
        sys.path.append(os.path.join(os.path.dirname(__file__), '../code/I3D'))
        
        from pytorch_i3d import InceptionI3d
        import torch
        
        # 创建模型
        model = InceptionI3d(400, in_channels=3)
        model.replace_logits(2000)
        
        # 尝试加载权重
        weights_path = os.environ.get('I3D_WEIGHTS_PATH')
        if os.path.exists(weights_path):
            device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
            state_dict = torch.load(weights_path, map_location=device)
            model.load_state_dict(state_dict)
            logger.info("✅ Model loading test passed")
            return True
        else:
            logger.warning("⚠️ Model weights not available for testing")
            return False
            
    except Exception as e:
        logger.error(f"❌ Model loading test failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Start Real-time I3D Sign Language Translation Server")
    parser.add_argument('--weights', type=str, help="Path to model weights file")
    parser.add_argument('--vocab', type=str, help="Path to vocabulary file")
    parser.add_argument('--port', type=int, default=8080, help="Server port")
    parser.add_argument('--host', type=str, default="0.0.0.0", help="Server host")
    parser.add_argument('--check-only', action='store_true', help="Only check dependencies and exit")
    parser.add_argument('--test-model', action='store_true', help="Test model loading")
    parser.add_argument('--max-connections', type=int, default=20, help="Max concurrent connections")
    
    args = parser.parse_args()
    
    # 设置环境变量
    if args.weights:
        os.environ['I3D_WEIGHTS_PATH'] = args.weights
    if args.vocab:
        os.environ['VOCABULARY_PATH'] = args.vocab
    if args.max_connections:
        os.environ['MAX_CONNECTIONS'] = str(args.max_connections)
    
    setup_environment()
    
    logger.info("🔍 Checking system requirements...")
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 检查I3D代码
    if not check_i3d_code():
        sys.exit(1)
    
    # 检查模型权重和词汇表
    weights_path = os.environ.get('I3D_WEIGHTS_PATH')
    vocab_path = os.environ.get('VOCABULARY_PATH')
    
    model_available = check_model_weights(weights_path)
    vocab_available = check_vocabulary(vocab_path)
    
    # 测试模型加载
    if args.test_model and model_available:
        model_test_passed = test_model_loading()
        if not model_test_passed:
            logger.error("❌ Model loading test failed")
            sys.exit(1)
    
    if args.check_only:
        if model_available and vocab_available:
            print("✅ All checks passed! Real-time server is ready to start.")
        else:
            print("⚠️  Server can start but some components are missing.")
        sys.exit(0)
    
    # 打印服务器信息
    print_server_info()
    
    if not model_available:
        print("⚠️  WARNING: Model weights not found!")
        print("   Server will start but real-time recognition will fail.")
        print("   Please ensure the I3D model is properly trained and weights are available.")
        print("")
    
    if not vocab_available:
        print("⚠️  WARNING: Vocabulary file not found!")
        print("   Server will use default vocabulary which may not be accurate.")
        print("")
    
    # 启动服务器
    try:
        logger.info("🚀 Starting real-time server...")
        from app_realtime import app, initialize_model
        import uvicorn
        
        # 初始化I3D模型
        logger.info("🤖 Initializing enhanced I3D model...")
        model_loaded = initialize_model()
        if model_loaded:
            logger.info("✅ Enhanced I3D model initialization successful!")
        else:
            logger.warning("⚠️ Model initialization failed, continuing without model")
            logger.warning("   Real-time recognition features will not work")
        
        logger.info(f"🎯 Starting server on {args.host}:{args.port}")
        uvicorn.run(
            app,
            host=args.host,
            port=args.port,
            log_level="info",
            access_log=True
        )
    except KeyboardInterrupt:
        logger.info("🛑 Real-time server stopped by user")
    except Exception as e:
        logger.error(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()