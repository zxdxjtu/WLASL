#!/usr/bin/env python3
"""
I3D Sign Language Translation Server Launcher
I3D手语翻译服务器启动器

This script handles model downloading, environment setup, and server launch.
此脚本处理模型下载、环境设置和服务器启动。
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
        import fastapi
        import uvicorn
        logger.info("✅ All dependencies are installed")
        return True
    except ImportError as e:
        logger.error(f"❌ Missing dependency: {e}")
        logger.error("Please install dependencies: pip install -r requirements.txt")
        return False

def check_model_weights(weights_path: str):
    """检查模型权重文件"""
    if os.path.exists(weights_path):
        logger.info(f"✅ Model weights found: {weights_path}")
        return True
    else:
        logger.warning(f"⚠️  Model weights not found: {weights_path}")
        logger.warning("Server will start without model. Training is required.")
        return False

def check_i3d_code():
    """检查I3D代码路径"""
    i3d_path = Path(__file__).parent.parent / "code" / "I3D"
    pytorch_i3d_path = i3d_path / "pytorch_i3d.py"
    
    if pytorch_i3d_path.exists():
        logger.info(f"✅ I3D code found: {i3d_path}")
        return True
    else:
        logger.error(f"❌ I3D code not found: {pytorch_i3d_path}")
        logger.error("Please ensure the I3D code is in the correct location")
        return False

def setup_environment():
    """设置环境变量"""
    # 设置默认路径
    if not os.environ.get('I3D_WEIGHTS_PATH'):
        default_weights = "../models/nslt_2000.pt"
        os.environ['I3D_WEIGHTS_PATH'] = default_weights
        logger.info(f"Set I3D_WEIGHTS_PATH to {default_weights}")
    
    if not os.environ.get('VOCABULARY_PATH'):
        default_vocab = "../start_kit/WLASL_v0.3.json"
        os.environ['VOCABULARY_PATH'] = default_vocab
        logger.info(f"Set VOCABULARY_PATH to {default_vocab}")
    
    # 设置CUDA设备
    if not os.environ.get('CUDA_VISIBLE_DEVICES'):
        os.environ['CUDA_VISIBLE_DEVICES'] = '0'

def print_server_info():
    """打印服务器信息"""
    import torch
    
    print("\n" + "="*60)
    print("🚀 I3D Sign Language Translation API Server")
    print("="*60)
    print(f"🔥 PyTorch version: {torch.__version__}")
    print(f"🎯 CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"🎮 GPU: {torch.cuda.get_device_name(0)}")
    print(f"📂 Model weights: {os.environ.get('I3D_WEIGHTS_PATH')}")
    print(f"📚 Vocabulary: {os.environ.get('VOCABULARY_PATH')}")
    print(f"🌐 Server URL: http://localhost:8080")
    print(f"🔌 WebSocket: ws://localhost:8080/ws/translate")
    print("="*60)

def main():
    parser = argparse.ArgumentParser(description="Start I3D Sign Language Translation Server")
    parser.add_argument('--weights', type=str, help="Path to model weights file")
    parser.add_argument('--vocab', type=str, help="Path to vocabulary file")
    parser.add_argument('--port', type=int, default=8080, help="Server port")
    parser.add_argument('--host', type=str, default="0.0.0.0", help="Server host")
    parser.add_argument('--check-only', action='store_true', help="Only check dependencies and exit")
    
    args = parser.parse_args()
    
    # 设置环境变量
    if args.weights:
        os.environ['I3D_WEIGHTS_PATH'] = args.weights
    if args.vocab:
        os.environ['VOCABULARY_PATH'] = args.vocab
    
    setup_environment()
    
    logger.info("🔍 Checking system requirements...")
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 检查I3D代码
    if not check_i3d_code():
        sys.exit(1)
    
    # 检查模型权重
    weights_path = os.environ.get('I3D_WEIGHTS_PATH')
    model_available = check_model_weights(weights_path)
    
    if args.check_only:
        if model_available:
            print("✅ All checks passed! Server is ready to start.")
        else:
            print("⚠️  Server can start but model is not available.")
        sys.exit(0)
    
    # 打印服务器信息
    print_server_info()
    
    if not model_available:
        print("⚠️  WARNING: Model weights not found!")
        print("   Server will start but predictions will fail until model is trained.")
        print("   Please refer to the training documentation to train the I3D model.")
        print("")
    
    # 启动服务器
    try:
        logger.info("🚀 Starting server...")
        from app import app, initialize_model
        import uvicorn
        
        # 初始化I3D模型
        logger.info("🤖 Initializing I3D model...")
        model_loaded = initialize_model()
        if model_loaded:
            logger.info("✅ Model initialization successful!")
        else:
            logger.warning("⚠️ Model initialization failed, continuing without model")
        
        uvicorn.run(
            app,
            host=args.host,
            port=args.port,
            log_level="info",
            access_log=True
        )
    except KeyboardInterrupt:
        logger.info("🛑 Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Server error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()