# MiMo-V2-TTS Proxy

**小米 MiMo-V2-TTS 代理服务器**

将标准 OpenAI TTS API 转换为小米 MiMo 对话式 API，让任何支持 OpenAI TTS 的应用都能使用小米 MiMo 的高质量语音合成。

## ✨ 特性

- 🎤 **高质量语音合成** - 基于小米 MiMo-V2-TTS 模型
- 🔌 **OpenAI 兼容** - 支持标准 `/v1/audio/speech` 端点
- 🎭 **多语音风格** - 支持温柔、活泼、沉稳等多种语音风格
- 🚀 **轻量级** - 纯 Python 实现，无需额外依赖
- 🔒 **本地代理** - API Key 保存在本地，安全可靠

## 📋 要求

- Python 3.7+
- 小米 MiMo API Key (从 [platform.xiaomimimo.com](https://platform.xiaomimimo.com) 获取)

## 🚀 快速开始

### 1. 获取 API Key

访问 [小米 MiMo 开放平台](https://platform.xiaomimimo.com) 注册并获取 API Key。

### 2. 配置 API Key

编辑 `mimo_tts_proxy.py`，修改 API Key：

```python
MIMO_API_KEY = "your-api-key-here"
```

或使用环境变量：

```bash
export MIMO_API_KEY="your-api-key-here"
```

### 3. 启动服务器

```bash
python3 mimo_tts_proxy.py --port 9876
```

### 4. 测试

```bash
curl -X POST http://127.0.0.1:9876/v1/audio/speech \
  -H "Content-Type: application/json" \
  -d '{
    "model": "mimo-v2-tts",
    "input": "你好，我是小米语音助手。",
    "voice": "温柔"
  }' -o output.wav
```

## 📖 API 文档

### POST /v1/audio/speech

标准 OpenAI TTS API 格式：

```json
{
  "model": "mimo-v2-tts",
  "input": "要转换的文本",
  "voice": "语音风格"
}
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 否 | 模型名称，默认 `mimo-v2-tts` |
| `input` | string | 是 | 要转换为语音的文本 |
| `voice` | string | 否 | 语音风格，默认 `default` |

**语音风格**：
- `温柔` - 温柔女声
- `活泼` - 活泼女声
- `沉稳` - 沉稳男声
- `default` - 默认语音
- 或任何描述词（如"像小孩子一样"、"像新闻主播"）

**返回**：
- Content-Type: `audio/wav`
- 格式: WAV 16-bit mono 24000 Hz

### GET /health

健康检查端点：

```bash
curl http://127.0.0.1:9876/health
# 返回: {"status": "ok", "service": "mimo-tts-proxy"}
```

## ⚙️ 配置

### 命令行参数

```bash
python3 mimo_tts_proxy.py --help
```

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--host` | 127.0.0.1 | 监听地址 |
| `--port` | 9876 | 监听端口 |

### 环境变量

| 变量 | 说明 |
|------|------|
| `MIMO_API_KEY` | 小米 MiMo API Key |

## 🔄 集成到 OpenClaw

编辑 OpenClaw 配置文件 `~/.openclaw/openclaw.json`：

```json
{
  "messages": {
    "tts": {
      "provider": "openai",
      "openai": {
        "baseUrl": "http://127.0.0.1:9876/v1",
        "model": "mimo-v2-tts",
        "voice": "温柔"
      }
    }
  }
}
```

## 🖥️ 开机自启 (systemd)

### 用户级服务

```bash
# 创建服务目录
mkdir -p ~/.config/systemd/user/

# 复制服务文件
cp mimo-tts-proxy.service ~/.config/systemd/user/

# 启用并启动
systemctl --user enable mimo-tts-proxy
systemctl --user start mimo-tts-proxy
```

### 系统级服务 (需要 sudo)

```bash
sudo cp mimo-tts-proxy.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable mimo-tts-proxy
sudo systemctl start mimo-tts-proxy
```

## 🔧 工作原理

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│   Client    │────▶│  MiMo TTS Proxy  │────▶│  MiMo API   │
│ (OpenAI格式) │     │  (格式转换)       │     │ (对话式API) │
└─────────────┘     └──────────────────┘     └─────────────┘
                            │
                            ▼
                    ┌──────────────┐
                    │ 音频 (WAV)   │
                    └──────────────┘
```

1. 客户端发送标准 OpenAI TTS 请求
2. 代理服务器转换为 MiMo 对话格式
3. 调用 MiMo API 生成语音
4. 提取音频数据并返回 WAV 格式

## 📝 开源协议

MIT License

## 🙏 致谢

- [小米 MiMo](https://platform.xiaomimimo.com) - 提供高质量的语音合成 API
- [OpenAI](https://openai.com) - TTS API 格式参考

## 📮 反馈

如有问题或建议，欢迎提交 [Issue](https://github.com/YangYishuo/mimo-tts-proxy/issues)。
