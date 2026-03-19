#!/usr/bin/env python3
"""
MiMo-V2-TTS 代理服务器
将标准 OpenAI TTS API 转换为 MiMo 对话式 API

启动: python3 mimo_tts_proxy.py --port 9876
"""
import json
import base64
import argparse
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.request
import urllib.error

# MiMo API 配置
MIMO_API_KEY = "sk-c8xxg0fcuc09srssyo5pi6hpsq27227bvursd78vdapilo29"
MIMO_API_URL = "https://api.xiaomimimo.com/v1/chat/completions"

class MiMoTTSProxy(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[MiMo-TTS] {args[0]}")
    
    def do_POST(self):
        """处理 POST 请求"""
        if self.path == "/v1/audio/speech":
            self.handle_tts_request()
        else:
            self.send_error(404, "Not Found")
    
    def do_GET(self):
        """健康检查"""
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "service": "mimo-tts-proxy"}).encode())
        else:
            self.send_error(404, "Not Found")
    
    def handle_tts_request(self):
        """处理 TTS 请求"""
        try:
            # 读取请求体
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            request_data = json.loads(body)
            
            # 提取参数
            input_text = request_data.get("input", "")
            model = request_data.get("model", "mimo-v2-tts")
            voice = request_data.get("voice", "default")
            
            print(f"  📝 输入文本: {input_text[:50]}...")
            print(f"  🎤 模型: {model}, 音色: {voice}")
            
            # 构造 MiMo 对话格式
            mimo_request = {
                "model": "mimo-v2-tts",
                "messages": [
                    {"role": "user", "content": f"请用{voice}的语气读出：{input_text}"},
                    {"role": "assistant", "content": input_text}
                ]
            }
            
            # 调用 MiMo API
            req = urllib.request.Request(
                MIMO_API_URL,
                data=json.dumps(mimo_request).encode('utf-8'),
                headers={
                    "Authorization": f"Bearer {MIMO_API_KEY}",
                    "Content-Type": "application/json"
                },
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
            
            # 提取音频数据
            audio_data = result.get("choices", [{}])[0].get("message", {}).get("audio", {}).get("data", "")
            
            if not audio_data:
                raise ValueError("No audio data in response")
            
            # 解码 base64 音频
            audio_bytes = base64.b64decode(audio_data)
            
            print(f"  ✅ 生成音频: {len(audio_bytes)} bytes")
            
            # 返回音频数据 (WAV 格式)
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", len(audio_bytes))
            self.end_headers()
            self.wfile.write(audio_bytes)
            
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            print(f"  ❌ MiMo API 错误: {e.code} - {error_body}")
            self.send_error(500, f"MiMo API Error: {error_body}")
        except Exception as e:
            print(f"  ❌ 错误: {e}")
            self.send_error(500, str(e))

def main():
    parser = argparse.ArgumentParser(description="MiMo-V2-TTS 代理服务器")
    parser.add_argument("--port", type=int, default=9876, help="监听端口 (默认: 9876)")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址 (默认: 127.0.0.1)")
    args = parser.parse_args()
    
    server = HTTPServer((args.host, args.port), MiMoTTSProxy)
    
    print(f"🎤 MiMo-V2-TTS 代理服务器启动")
    print(f"  地址: http://{args.host}:{args.port}")
    print(f"  端点: POST /v1/audio/speech")
    print(f"  健康检查: GET /health")
    print(f"  API Key: {MIMO_API_KEY[:20]}...")
    print()
    print("按 Ctrl+C 停止服务器")
    print("-" * 50)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")
        server.shutdown()

if __name__ == "__main__":
    main()
