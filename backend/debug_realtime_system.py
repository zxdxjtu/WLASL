#!/usr/bin/env python3
"""
Comprehensive debugging script for the real-time sign language recognition system
"""

import asyncio
import json
import base64
import time
import logging
from datetime import datetime
import websockets
import requests
import cv2
import numpy as np
from PIL import Image
import io

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SystemDebugger:
    def __init__(self, backend_url="http://localhost:8081", websocket_url="ws://localhost:8081/ws/realtime"):
        self.backend_url = backend_url
        self.websocket_url = websocket_url
        self.test_results = []
    
    def log_test(self, test_name, success, message, details=None):
        """Log test results"""
        result = {
            'test': test_name,
            'success': success,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'details': details or {}
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        logger.info(f"{status} {test_name}: {message}")
        if details:
            logger.info(f"   Details: {details}")
    
    def test_backend_health(self):
        """Test 1: Backend server health check"""
        try:
            response = requests.get(f"{self.backend_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.log_test(
                    "Backend Health Check", 
                    True, 
                    "Backend server is healthy",
                    {
                        'model_loaded': data.get('model_loaded'),
                        'active_connections': data.get('active_connections'),
                        'device': data.get('device')
                    }
                )
                return True
            else:
                self.log_test(
                    "Backend Health Check", 
                    False, 
                    f"Backend returned status {response.status_code}",
                    {'response': response.text}
                )
                return False
        except Exception as e:
            self.log_test(
                "Backend Health Check", 
                False, 
                f"Backend connection failed: {str(e)}"
            )
            return False
    
    def test_frontend_server(self):
        """Test 2: Frontend server availability"""
        try:
            response = requests.get("http://localhost:3001", timeout=5)
            if response.status_code == 200:
                self.log_test(
                    "Frontend Server Check", 
                    True, 
                    "Frontend server is responding"
                )
                return True
            else:
                self.log_test(
                    "Frontend Server Check", 
                    False, 
                    f"Frontend returned status {response.status_code}"
                )
                return False
        except Exception as e:
            self.log_test(
                "Frontend Server Check", 
                False, 
                f"Frontend connection failed: {str(e)}"
            )
            return False
    
    async def test_websocket_connection(self):
        """Test 3: WebSocket connection establishment"""
        try:
            logger.info("Attempting WebSocket connection...")
            
            async with websockets.connect(
                self.websocket_url,
                ping_interval=None
            ) as websocket:
                
                logger.info("WebSocket connected, waiting for welcome message...")
                
                # Wait for connection_established message
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=5)
                    data = json.loads(message)
                    
                    if data.get('type') == 'connection_established':
                        self.log_test(
                            "WebSocket Connection", 
                            True, 
                            "WebSocket connected and received welcome message",
                            {
                                'connection_id': data.get('data', {}).get('connection_id'),
                                'model_loaded': data.get('data', {}).get('model_loaded'),
                                'vocabulary_size': data.get('data', {}).get('vocabulary_size')
                            }
                        )
                        return True, data.get('data', {}).get('connection_id')
                    else:
                        self.log_test(
                            "WebSocket Connection", 
                            False, 
                            f"Unexpected first message type: {data.get('type')}",
                            {'message': data}
                        )
                        return False, None
                        
                except asyncio.TimeoutError:
                    self.log_test(
                        "WebSocket Connection", 
                        False, 
                        "Timeout waiting for welcome message"
                    )
                    return False, None
                    
        except Exception as e:
            self.log_test(
                "WebSocket Connection", 
                False, 
                f"WebSocket connection failed: {str(e)}"
            )
            return False, None
    
    def create_test_frame(self):
        """Create a test frame for debugging"""
        # Create a simple test image (224x224 RGB)
        image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        
        # Convert to PIL Image
        pil_image = Image.fromarray(image)
        
        # Convert to base64
        buffer = io.BytesIO()
        pil_image.save(buffer, format='JPEG', quality=80)
        image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return f"data:image/jpeg;base64,{image_base64}"
    
    async def test_frame_processing(self, websocket, connection_id):
        """Test 4: Frame processing pipeline"""
        try:
            logger.info("Testing frame processing...")
            
            # Create test frame
            test_frame = self.create_test_frame()
            
            # Send frame
            frame_message = {
                "type": "frame",
                "data": {
                    "frame": test_frame,
                    "timestamp": int(time.time() * 1000)
                }
            }
            
            logger.info(f"Sending test frame (size: {len(test_frame)} chars)")
            await websocket.send(json.dumps(frame_message))
            
            # Wait for response (or timeout)
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=10)
                data = json.loads(response)
                
                logger.info(f"Received response: type={data.get('type')}")
                
                if data.get('type') == 'recognition_result':
                    self.log_test(
                        "Frame Processing", 
                        True, 
                        "Frame processed successfully",
                        {
                            'processing_time': data.get('data', {}).get('processing_time'),
                            'current_prediction': data.get('data', {}).get('current_prediction')
                        }
                    )
                    return True
                elif data.get('type') == 'error':
                    self.log_test(
                        "Frame Processing", 
                        False, 
                        f"Server error processing frame: {data.get('data', {}).get('message')}",
                        {'error_details': data.get('data')}
                    )
                    return False
                else:
                    self.log_test(
                        "Frame Processing", 
                        False, 
                        f"Unexpected response type: {data.get('type')}",
                        {'response': data}
                    )
                    return False
                    
            except asyncio.TimeoutError:
                self.log_test(
                    "Frame Processing", 
                    False, 
                    "Timeout waiting for frame processing response"
                )
                return False
                
        except Exception as e:
            self.log_test(
                "Frame Processing", 
                False, 
                f"Frame processing test failed: {str(e)}"
            )
            return False
    
    async def test_ping_pong(self, websocket):
        """Test 5: Ping-pong communication"""
        try:
            logger.info("Testing ping-pong communication...")
            
            ping_message = {
                "type": "ping",
                "data": {
                    "timestamp": int(time.time() * 1000)
                }
            }
            
            await websocket.send(json.dumps(ping_message))
            
            # Wait for pong response
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5)
                data = json.loads(response)
                
                if data.get('type') == 'pong':
                    self.log_test(
                        "Ping-Pong Communication", 
                        True, 
                        "Ping-pong successful",
                        {'latency': 'calculated from timestamps'}
                    )
                    return True
                else:
                    self.log_test(
                        "Ping-Pong Communication", 
                        False, 
                        f"Expected pong, got: {data.get('type')}",
                        {'response': data}
                    )
                    return False
                    
            except asyncio.TimeoutError:
                self.log_test(
                    "Ping-Pong Communication", 
                    False, 
                    "Timeout waiting for pong response"
                )
                return False
                
        except Exception as e:
            self.log_test(
                "Ping-Pong Communication", 
                False, 
                f"Ping-pong test failed: {str(e)}"
            )
            return False
    
    async def run_websocket_tests(self):
        """Run all WebSocket tests"""
        try:
            logger.info("Starting comprehensive WebSocket tests...")
            
            async with websockets.connect(
                self.websocket_url,
                ping_interval=None
            ) as websocket:
                
                # Test connection establishment
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=5)
                    data = json.loads(message)
                    connection_id = data.get('data', {}).get('connection_id')
                    
                    if data.get('type') == 'connection_established':
                        logger.info(f"✅ Connected with ID: {connection_id}")
                    else:
                        logger.error(f"❌ Unexpected first message: {data.get('type')}")
                        return False
                        
                except asyncio.TimeoutError:
                    logger.error("❌ Timeout waiting for connection establishment")
                    return False
                
                # Test ping-pong
                await self.test_ping_pong(websocket)
                
                # Test frame processing
                await self.test_frame_processing(websocket, connection_id)
                
                logger.info("WebSocket tests completed")
                return True
                
        except Exception as e:
            logger.error(f"WebSocket tests failed: {str(e)}")
            return False
    
    async def run_all_tests(self):
        """Run comprehensive system debugging"""
        logger.info("🚀 Starting comprehensive system debugging...")
        logger.info("=" * 60)
        
        # Test 1: Backend health
        backend_healthy = self.test_backend_health()
        
        # Test 2: Frontend server
        frontend_healthy = self.test_frontend_server()
        
        # Test 3-5: WebSocket tests
        if backend_healthy:
            websocket_success = await self.run_websocket_tests()
        else:
            websocket_success = False
            self.log_test("WebSocket Tests", False, "Skipped due to backend issues")
        
        # Generate report
        self.generate_report()
        
        return all(test['success'] for test in self.test_results)
    
    def generate_report(self):
        """Generate debugging report"""
        logger.info("=" * 60)
        logger.info("📊 DEBUGGING REPORT")
        logger.info("=" * 60)
        
        passed = sum(1 for test in self.test_results if test['success'])
        total = len(self.test_results)
        
        logger.info(f"Tests passed: {passed}/{total}")
        logger.info("")
        
        for test in self.test_results:
            status = "✅" if test['success'] else "❌"
            logger.info(f"{status} {test['test']}")
            logger.info(f"   {test['message']}")
            if test['details']:
                for key, value in test['details'].items():
                    logger.info(f"   {key}: {value}")
            logger.info("")
        
        # Recommendations
        logger.info("🔧 RECOMMENDATIONS:")
        failed_tests = [test for test in self.test_results if not test['success']]
        
        if not failed_tests:
            logger.info("✅ All tests passed! The system appears to be working correctly.")
            logger.info("   If the frontend is still not working, the issue might be:")
            logger.info("   1. Browser-specific JavaScript errors")
            logger.info("   2. Camera permission issues")
            logger.info("   3. Frontend build or routing problems")
        else:
            for test in failed_tests:
                logger.info(f"❌ {test['test']} failed:")
                logger.info(f"   Issue: {test['message']}")
                
                if "Backend Health" in test['test']:
                    logger.info("   Solution: Check if backend server is running and model is loaded")
                elif "Frontend Server" in test['test']:
                    logger.info("   Solution: Check if frontend dev server is running on port 3001")
                elif "WebSocket" in test['test']:
                    logger.info("   Solution: Check WebSocket endpoint and network connectivity")
                elif "Frame Processing" in test['test']:
                    logger.info("   Solution: Check model loading and inference engine")
        
        logger.info("=" * 60)

async def main():
    debugger = SystemDebugger()
    success = await debugger.run_all_tests()
    
    if success:
        logger.info("🎉 All tests passed! System is ready for use.")
    else:
        logger.info("⚠️  Some tests failed. Please check the recommendations above.")
    
    return success

if __name__ == "__main__":
    asyncio.run(main())