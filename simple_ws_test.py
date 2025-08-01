#!/usr/bin/env python3
"""
简单的WebSocket连接测试
Simple WebSocket Connection Test
"""

import asyncio
import json
import websockets.client

async def test_connection():
    """测试WebSocket连接"""
    try:
        print("🔗 Connecting to ws://localhost:8081/ws/realtime...")
        
        # 创建连接
        websocket = await websockets.client.connect("ws://localhost:8081/ws/realtime")
        print("✅ Connected successfully!")
        
        # 等待连接消息
        message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
        data = json.loads(message)
        print(f"✅ Received connection message: {data['type']}")
        print(f"   Model loaded: {data.get('data', {}).get('model_loaded', False)}")
        
        # 发送ping测试
        ping_msg = {
            'type': 'ping',
            'data': {'timestamp': 1234567890}
        }
        await websocket.send(json.dumps(ping_msg))
        print("📤 Sent ping message")
        
        # 等待pong
        pong = await asyncio.wait_for(websocket.recv(), timeout=5.0)
        pong_data = json.loads(pong)
        print(f"✅ Received pong: {pong_data['type']}")
        
        # 关闭连接
        await websocket.close()
        print("🔚 Connection closed")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_connection())
    print(f"\n{'✅ Test PASSED' if result else '❌ Test FAILED'}")