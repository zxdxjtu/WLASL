#!/usr/bin/env python3
"""
Targeted debugging for frame processing timeout issue
"""

import asyncio
import json
import base64
import time
import logging
import websockets
import numpy as np
from PIL import Image
import io

# Configure detailed logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

async def test_frame_processing_detailed():
    """Detailed frame processing test with step-by-step debugging"""
    websocket_url = "ws://localhost:8081/ws/realtime"
    
    logger.info("🔍 Starting detailed frame processing debug...")
    
    try:
        async with websockets.connect(websocket_url, ping_interval=None) as websocket:
            logger.info("✅ WebSocket connected")
            
            # Wait for connection_established message
            logger.info("⏳ Waiting for connection_established message...")
            message = await asyncio.wait_for(websocket.recv(), timeout=5)
            data = json.loads(message)
            logger.info(f"📨 Received: {data.get('type')}")
            
            if data.get('type') != 'connection_established':
                logger.error(f"❌ Expected connection_established, got {data.get('type')}")
                return False
            
            connection_id = data.get('data', {}).get('connection_id')
            logger.info(f"🆔 Connection ID: {connection_id}")
            
            # Create small test frame
            logger.info("🖼️ Creating test frame...")
            image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
            pil_image = Image.fromarray(image)
            buffer = io.BytesIO()
            pil_image.save(buffer, format='JPEG', quality=80)
            image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            frame_data = f"data:image/jpeg;base64,{image_base64}"
            
            logger.info(f"📏 Frame size: {len(frame_data)} characters")
            
            # Send frame with detailed timing
            frame_message = {
                "type": "frame",
                "data": {
                    "frame": frame_data,
                    "timestamp": int(time.time() * 1000)
                }
            }
            
            logger.info("📤 Sending frame message...")
            send_time = time.time()
            await websocket.send(json.dumps(frame_message))
            logger.info(f"✅ Frame sent in {(time.time() - send_time)*1000:.2f}ms")
            
            # Wait for response with extended timeout and progress logging
            logger.info("⏳ Waiting for response...")
            timeout_duration = 30  # Extended timeout
            check_interval = 2  # Check every 2 seconds
            
            for i in range(0, timeout_duration, check_interval):
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=check_interval)
                    response_time = time.time()
                    processing_time = (response_time - send_time) * 1000
                    
                    logger.info(f"📨 Response received after {processing_time:.2f}ms")
                    
                    try:
                        response_data = json.loads(response)
                        response_type = response_data.get('type')
                        logger.info(f"📋 Response type: {response_type}")
                        
                        if response_type == 'recognition_result':
                            logger.info("✅ Frame processing successful!")
                            data = response_data.get('data', {})
                            logger.info(f"   Processing time: {data.get('processing_time')}ms")
                            logger.info(f"   Current prediction: {data.get('current_prediction')}")
                            logger.info(f"   Performance: {data.get('performance')}")
                            return True
                            
                        elif response_type == 'error':
                            logger.error(f"❌ Server error: {response_data.get('data', {}).get('message')}")
                            logger.error(f"   Error details: {response_data.get('data')}")
                            return False
                            
                        else:
                            logger.warning(f"⚠️ Unexpected response type: {response_type}")
                            logger.warning(f"   Full response: {response_data}")
                            # Continue waiting for the actual recognition result
                            
                    except json.JSONDecodeError as e:
                        logger.error(f"❌ Failed to parse response as JSON: {e}")
                        logger.error(f"   Raw response: {response[:200]}...")
                        return False
                        
                except asyncio.TimeoutError:
                    elapsed = send_time + i + check_interval - time.time()
                    logger.info(f"⏳ Still waiting... ({i + check_interval}s elapsed)")
                    continue
                    
            logger.error(f"❌ Timeout after {timeout_duration}s waiting for frame processing response")
            return False
            
    except Exception as e:
        logger.error(f"❌ Frame processing test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_multiple_frames():
    """Test processing multiple frames to see if it's a first-frame issue"""
    websocket_url = "ws://localhost:8081/ws/realtime"
    
    logger.info("🔄 Testing multiple frame processing...")
    
    try:
        async with websockets.connect(websocket_url, ping_interval=None) as websocket:
            # Wait for connection
            await websocket.recv()
            logger.info("📡 Connected, sending multiple frames...")
            
            # Send 3 frames with small delays
            for i in range(3):
                logger.info(f"📤 Sending frame {i+1}/3...")
                
                # Create frame
                image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
                pil_image = Image.fromarray(image)
                buffer = io.BytesIO()
                pil_image.save(buffer, format='JPEG', quality=80)
                image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
                frame_data = f"data:image/jpeg;base64,{image_base64}"
                
                # Send frame
                frame_message = {
                    "type": "frame",
                    "data": {
                        "frame": frame_data,
                        "timestamp": int(time.time() * 1000)
                    }
                }
                
                await websocket.send(json.dumps(frame_message))
                
                # Brief delay between frames
                await asyncio.sleep(0.1)
            
            logger.info("⏳ Waiting for any responses...")
            
            # Wait for responses
            for i in range(10):  # Wait up to 10 seconds
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=1)
                    data = json.loads(response)
                    logger.info(f"📨 Response {i+1}: {data.get('type')}")
                    if data.get('type') == 'recognition_result':
                        logger.info("✅ Got recognition result!")
                        return True
                except asyncio.TimeoutError:
                    continue
                except Exception as e:
                    logger.error(f"❌ Error receiving response: {e}")
                    break
            
            logger.error("❌ No recognition results received")
            return False
            
    except Exception as e:
        logger.error(f"❌ Multiple frame test failed: {str(e)}")
        return False

async def main():
    logger.info("🚀 Starting targeted frame processing debugging...")
    logger.info("=" * 60)
    
    # Test 1: Detailed single frame processing
    logger.info("\n🎯 Test 1: Detailed single frame processing")
    success1 = await test_frame_processing_detailed()
    
    # Test 2: Multiple frames
    logger.info("\n🎯 Test 2: Multiple frame processing")
    success2 = await test_multiple_frames()
    
    logger.info("\n" + "=" * 60)
    logger.info("📊 FRAME PROCESSING DEBUG RESULTS")
    logger.info("=" * 60)
    logger.info(f"Single frame test: {'✅ PASS' if success1 else '❌ FAIL'}")
    logger.info(f"Multiple frame test: {'✅ PASS' if success2 else '❌ FAIL'}")
    
    if not success1 and not success2:
        logger.info("\n🔧 DIAGNOSIS:")
        logger.info("❌ Frame processing is completely non-functional")
        logger.info("   Possible causes:")
        logger.info("   1. Model inference is hanging or crashing")
        logger.info("   2. RealTimeInferenceEngine has a bug")
        logger.info("   3. Async processing is deadlocked")
        logger.info("   4. Model weights are corrupted")
        logger.info("   5. CUDA/GPU issues causing hangs")
    elif success1 or success2:
        logger.info("\n🎉 Frame processing is working!")
    
    return success1 or success2

if __name__ == "__main__":
    asyncio.run(main())