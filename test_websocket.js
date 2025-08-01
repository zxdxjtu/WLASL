#!/usr/bin/env node
/**
 * WebSocket连接测试脚本
 * 用于测试WebSocket端点的可访问性
 */

const WebSocket = require('ws');

function testWebSocketConnection(url, name) {
    console.log(`\n🔌 测试 ${name}: ${url}`);
    
    return new Promise((resolve) => {
        const ws = new WebSocket(url);
        let connected = false;
        
        const timeout = setTimeout(() => {
            if (!connected) {
                console.log(`❌ ${name}: 连接超时 (5秒)`);
                ws.terminate();
                resolve(false);
            }
        }, 5000);
        
        ws.on('open', () => {
            connected = true;
            clearTimeout(timeout);
            console.log(`✅ ${name}: 连接成功`);
            
            // 发送测试消息
            ws.send(JSON.stringify({
                type: 'ping',
                data: { timestamp: Date.now() }
            }));
        });
        
        ws.on('message', (data) => {
            try {
                const message = JSON.parse(data.toString());
                console.log(`📨 ${name}: 收到消息`, message.type);
                ws.close();
                resolve(true);
            } catch (err) {
                console.log(`📨 ${name}: 收到数据 (非JSON):`, data.toString().substring(0, 100));
                ws.close();
                resolve(true);
            }
        });
        
        ws.on('close', (code, reason) => {
            if (connected) {
                console.log(`🔚 ${name}: 连接关闭 (${code})`, reason.toString());
            }
        });
        
        ws.on('error', (error) => {
            clearTimeout(timeout);
            console.log(`❌ ${name}: 连接错误`, error.message);
            resolve(false);
        });
    });
}

async function main() {
    console.log('🧪 WebSocket连接测试开始...\n');
    
    // 测试不同的WebSocket端点
    const tests = [
        { url: 'ws://localhost:8080/ws/realtime', name: 'Realtime API (8080)' },
        { url: 'ws://localhost:8081/ws/realtime', name: 'Realtime API (8081)' },
        { url: 'ws://localhost:8080/ws/translate', name: 'Legacy API (8080)' }
    ];
    
    let successCount = 0;
    
    for (const test of tests) {
        const success = await testWebSocketConnection(test.url, test.name);
        if (success) successCount++;
        
        // 等待1秒再测试下一个
        await new Promise(resolve => setTimeout(resolve, 1000));
    }
    
    console.log(`\n📊 测试结果: ${successCount}/${tests.length} 成功`);
    
    if (successCount === 0) {
        console.log('\n🚨 所有WebSocket连接都失败了！');
        console.log('请检查:');
        console.log('1. 后端服务器是否已启动？');
        console.log('2. 端口是否正确？');
        console.log('3. WebSocket端点是否正确配置？');
    } else {
        console.log(`\n✅ 至少有 ${successCount} 个WebSocket端点可用`);
    }
}

main().catch(console.error);