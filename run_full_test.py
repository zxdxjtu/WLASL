#!/usr/bin/env python3
"""
Complete Real-time Sign Language Recognition System Test Runner
完整的实时手语识别系统测试运行器

This script:
1. Checks system requirements
2. Starts the backend server
3. Runs comprehensive tests
4. Generates test report
"""

import os
import sys
import time
import subprocess
import requests
import asyncio
import json
from pathlib import Path
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SystemTestRunner:
    """系统测试运行器"""
    
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.project_root = Path(__file__).parent
        self.backend_path = self.project_root / "backend"
        self.frontend_path = self.project_root / "frontend"
        
    def check_prerequisites(self) -> bool:
        """检查前置条件"""
        logger.info("🔍 Checking prerequisites...")
        
        issues = []
        
        # 检查Python模块
        try:
            import torch
            import cv2
            import numpy as np
            import fastapi
            import uvicorn
            import websockets
            logger.info("✅ All Python dependencies available")
        except ImportError as e:
            issues.append(f"Missing Python dependency: {e}")
        
        # 检查后端文件
        required_backend_files = [
            "app_realtime.py",
            "realtime_engine.py",
            "start_realtime_server.py"
        ]
        
        for file in required_backend_files:
            if not (self.backend_path / file).exists():
                issues.append(f"Missing backend file: {file}")
        
        if not issues:
            logger.info("✅ All prerequisites satisfied")
            return True
        else:
            logger.error("❌ Prerequisites not satisfied:")
            for issue in issues:
                logger.error(f"   - {issue}")
            return False
    
    def start_backend_server(self, port: int = 8080) -> bool:
        """启动后端服务器"""
        logger.info("🚀 Starting backend server...")
        
        try:
            # 启动实时API服务器
            cmd = [
                sys.executable,
                str(self.backend_path / "start_realtime_server.py"),
                "--port", str(port),
                "--host", "0.0.0.0"
            ]
            
            self.backend_process = subprocess.Popen(
                cmd,
                cwd=str(self.backend_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # 等待服务器启动
            max_wait = 30  # 最多等待30秒
            for i in range(max_wait):
                try:
                    response = requests.get(f"http://localhost:{port}/health", timeout=2)
                    if response.status_code == 200:
                        logger.info(f"✅ Backend server started successfully on port {port}")
                        return True
                except requests.exceptions.RequestException:
                    pass
                
                time.sleep(1)
                logger.info(f"   Waiting for server... ({i+1}/{max_wait})")
            
            logger.error("❌ Backend server failed to start within timeout")
            self.stop_backend_server()
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to start backend server: {e}")
            return False
    
    def stop_backend_server(self):
        """停止后端服务器"""
        if self.backend_process:
            logger.info("🛑 Stopping backend server...")
            self.backend_process.terminate()
            try:
                self.backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.backend_process.kill()
                self.backend_process.wait()
            self.backend_process = None
    
    def start_frontend_server(self, port: int = 3000) -> bool:
        """启动前端开发服务器"""
        logger.info("🌐 Starting frontend server...")
        
        try:
            # 检查是否已安装依赖
            if not (self.frontend_path / "node_modules").exists():
                logger.info("📦 Installing frontend dependencies...")
                install_process = subprocess.run(
                    ["npm", "install"],
                    cwd=str(self.frontend_path),
                    capture_output=True,
                    text=True,
                    timeout=300  # 5分钟超时
                )
                
                if install_process.returncode != 0:
                    logger.error("❌ Failed to install frontend dependencies")
                    logger.error(install_process.stderr)
                    return False
            
            # 启动开发服务器
            self.frontend_process = subprocess.Popen(
                ["npm", "run", "dev", "--", "--port", str(port)],
                cwd=str(self.frontend_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # 等待前端服务器启动
            max_wait = 30
            for i in range(max_wait):
                try:
                    response = requests.get(f"http://localhost:{port}", timeout=2)
                    if response.status_code == 200:
                        logger.info(f"✅ Frontend server started successfully on port {port}")
                        return True
                except requests.exceptions.RequestException:
                    pass
                
                time.sleep(1)
                logger.info(f"   Waiting for frontend... ({i+1}/{max_wait})")
            
            logger.warning("⚠️  Frontend server may not have started properly")
            return True  # 前端不是必需的，继续测试
            
        except Exception as e:
            logger.error(f"❌ Failed to start frontend server: {e}")
            return True  # 前端失败不影响后端测试
    
    def stop_frontend_server(self):
        """停止前端服务器"""
        if self.frontend_process:
            logger.info("🛑 Stopping frontend server...")
            self.frontend_process.terminate()
            try:
                self.frontend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.frontend_process.kill()
                self.frontend_process.wait()
            self.frontend_process = None
    
    async def run_system_tests(self) -> dict:
        """运行系统测试"""
        logger.info("🧪 Running system tests...")
        
        # 导入测试模块
        sys.path.append(str(self.project_root))
        from test_realtime_system import RealtimeSystemTester
        
        tester = RealtimeSystemTester("localhost:8081")
        return await tester.run_all_tests()
    
    def generate_report(self, test_results: dict):
        """生成测试报告"""
        logger.info("📋 Generating test report...")
        
        report_path = self.project_root / "test_report.json"
        
        # 添加系统信息
        report = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "system_info": {
                "python_version": sys.version,
                "platform": sys.platform,
                "project_root": str(self.project_root)
            },
            "test_results": test_results
        }
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📄 Test report saved to: {report_path}")
        
        # 打印摘要
        summary = test_results.get('summary', {})
        logger.info("\n" + "="*60)
        logger.info("📊 FINAL TEST SUMMARY")
        logger.info("="*60)
        logger.info(f"✅ Passed Tests: {summary.get('passed', 0)}")
        logger.info(f"❌ Failed Tests: {summary.get('failed', 0)}")
        logger.info(f"📊 Total Tests: {summary.get('total', 0)}")
        logger.info(f"📈 Success Rate: {summary.get('success_rate', 0):.1f}%")
        
        if summary.get('failed', 0) == 0:
            logger.info("🎉 ALL TESTS PASSED! System is ready for production.")
        else:
            logger.info("⚠️  Some tests failed. Please review the issues.")
    
    async def run_full_test(self):
        """运行完整测试"""
        logger.info("🚀 Starting Full System Test")
        logger.info("="*60)
        
        try:
            # 1. 检查前置条件
            if not self.check_prerequisites():
                logger.error("❌ Prerequisites check failed")
                return False
            
            # 2. 启动后端服务器
            if not self.start_backend_server():
                logger.error("❌ Backend server startup failed") 
                return False
            
            # 3. 启动前端服务器（可选）
            self.start_frontend_server()
            
            # 4. 等待服务稳定
            logger.info("⏳ Waiting for services to stabilize...")
            await asyncio.sleep(3)
            
            # 5. 运行系统测试
            test_results = await self.run_system_tests()
            
            # 6. 生成报告
            self.generate_report(test_results)
            
            # 7. 返回结果
            return test_results['summary']['failed'] == 0
            
        except KeyboardInterrupt:
            logger.info("🛑 Test interrupted by user")
            return False
        except Exception as e:
            logger.error(f"❌ Test failed with error: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            # 清理资源
            self.stop_backend_server()
            self.stop_frontend_server()
    
    def print_usage_instructions(self):
        """打印使用说明"""
        logger.info("\n" + "="*60)
        logger.info("📖 USAGE INSTRUCTIONS")
        logger.info("="*60)
        logger.info("To manually start the system:")
        logger.info("")
        logger.info("1. Start Backend:")
        logger.info("   cd backend")
        logger.info("   python start_realtime_server.py")
        logger.info("")
        logger.info("2. Start Frontend:")
        logger.info("   cd frontend")
        logger.info("   npm install  # if not already installed")
        logger.info("   npm run dev")
        logger.info("")
        logger.info("3. Access the application:")
        logger.info("   http://localhost:3000  (Real-time recognition)")
        logger.info("   http://localhost:3000/batch  (Batch processing)")
        logger.info("")
        logger.info("4. API Endpoints:")
        logger.info("   http://localhost:8080/health  (Server health)")
        logger.info("   http://localhost:8080/stats   (Performance stats)")
        logger.info("   ws://localhost:8080/ws/realtime  (WebSocket)")

async def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run complete system test")
    parser.add_argument('--skip-frontend', action='store_true', help='Skip frontend server startup')
    parser.add_argument('--backend-port', type=int, default=8080, help='Backend server port')
    parser.add_argument('--frontend-port', type=int, default=3000, help='Frontend server port')
    
    args = parser.parse_args()
    
    runner = SystemTestRunner()
    
    # 运行完整测试
    success = await runner.run_full_test()
    
    # 打印使用说明
    runner.print_usage_instructions()
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))