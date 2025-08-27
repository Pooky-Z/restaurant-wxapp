# 餐厅微信小程序测试命令手册

## 环境准备

### 1. 启动Redis服务
```bash
# Ubuntu/Debian
sudo systemctl start redis-server
sudo systemctl status redis-server

# CentOS/RHEL
sudo systemctl start redis
sudo systemctl status redis

# macOS
brew services start redis
brew services info redis

# 验证Redis连接
redis-cli ping
# 预期输出: PONG
```

### 2. 安装项目依赖
```bash
cd /home/hadoop/workspace/wordaigen/restaurant-wxapp/backend
pip install -r requirements.txt
```

### 3. 配置环境变量
```bash
# 复制环境模板
cp .env.example .env

# 编辑配置文件，填入你的API密钥
nano .env
# 或
vim .env
```

## Redis缓存系统测试

### 测试Redis连接
```bash
# 运行缓存测试脚本
python test_cache.py


### 查看Redis缓存内容
```bash
# 查看所有缓存键
redis-cli keys "restaurant:wxapp:*"

# 查看特定缓存内容
redis-cli get "restaurant:wxapp:api_calls:$(date +%Y-%m-%d)"

# 查看缓存统计信息
redis-cli info keyspace
redis-cli info memory
```

### 缓存调试命令
```bash
# 查看今日API调用次数
python -c "
from cache_manager import cache_manager
from datetime import datetime
today = datetime.now().strftime('%Y-%m-%d')
count = cache_manager.get(f'restaurant:wxapp:api_calls:{today}')
print(f'今日API调用次数: {count or 0}')
"

# 清空所有缓存（谨慎使用）
redis-cli FLUSHALL

# 清空当前数据库缓存
redis-cli FLUSHDB
```

## 后端服务测试

### 1. 启动后端服务
```bash
# 开发模式启动
python app.py

# 生产模式启动
gunicorn app:app -b 0.0.0.0:5000 --workers=4

# 后台启动（使用nohup）
nohup python app.py > backend.log 2>&1 &
tail -f backend.log
```

### 2. 测试API接口

#### 健康检查
```bash
curl http://localhost:5000/
```

#### 单张图片上传测试
```bash
# 准备测试图片
touch uploads/test1.jpg uploads/test2.jpg uploads/test3.jpg

# 测试单张图片上传
curl -X POST http://218.90.188.22:27201/api/upload \
  -F "image=@uploads/test1.jpg"

# 预期返回格式:
# {"url":"/api/uploads/test1.jpg","filename":"test1.jpg"}
```

#### 多张图片上传测试
```bash
# 测试多张图片上传（最大9张）
curl -X POST http://localhost:5000/api/upload_multiple \
  -F "images=@uploads/test1.jpg" \
  -F "images=@uploads/test2.jpg" \
  -F "images=@uploads/test3.jpg"

# 预期返回格式:
# {"urls":["/api/uploads/test1.jpg","/api/uploads/test2.jpg","..."],"count":3}
```

#### AI文案生成测试

##### 基础测试（带缓存）
```bash
# 测试小红书风格文案
curl -X POST http://localhost:5000/api/generate_ai \
  -H "Content-Type: application/json" \
  -d '{
    "platform": "xiaohongshu",
    "keywords": ["沛家PANICHII", "西班牙酸汤黑虎虾", "高级"],
    "image_urls": ["/api/uploads/test1.jpg", "/api/uploads/test2.jpg"]
  }'

# 测试抖音风格文案
curl -X POST http://localhost:5000/api/generate_ai \
  -H "Content-Type: application/json" \
  -d '{
    "platform": "douyin",
    "keywords": ["烧烤", "夜宵", "啤酒"],
    "image_urls": ["/api/uploads/test1.jpg", "/api/uploads/test2.jpg"]
  }'

# 测试美团评价风格
curl -X POST http://localhost:5000/api/generate_ai \
  -H "Content-Type: application/json" \
  -d '{
    "platform": "meituan",
    "keywords": ["性价比", "人均", "推荐"]
  }'
```

##### 缓存测试
```bash
# 第一次调用（会调用API）
curl -X POST http://localhost:5000/api/generate_ai \
  -H "Content-Type: application/json" \
  -d '{
    "platform": "xiaohongshu",
    "keywords": ["测试", "缓存"],
    "image_urls": ["/api/uploads/test1.jpg"]
  }'

# 立即再次调用相同参数（应该返回缓存）
curl -X POST http://localhost:5000/api/generate_ai \
  -H "Content-Type: application/json" \
  -d '{
    "platform": "xiaohongshu",
    "keywords": ["测试", "缓存"],
    "image_urls": ["/api/uploads/test1.jpg"]
  }'
```

## ngrok内网穿透测试

### 1. 启动ngrok
```bash
# 确保后端服务已启动
ps aux | grep app.py

# 启动ngrok隧道
./start-ngxrok.sh

# 或使用自定义端口
ngrok http 5000 --region=ap
```

### 2. 检查ngrok状态
```bash
# 查看ngrok状态
./check-ngrok.sh

# 查看ngrok日志
tail -f ngrok.log

# 获取ngrok公网URL
curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url'
```

### 3. 测试ngrok连接
```bash
# 获取ngrok URL
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url')

# 测试ngrok接口
curl -X POST "${NGROK_URL}/api/generate_ai" \
  -H "Content-Type: application/json" \
  -d '{
    "platform": "xiaohongshu",
    "keywords": ["ngrok", "测试"]
  }'
```

## 微信小程序测试

### 1. 配置微信小程序
```bash
# 修改小程序配置
nano miniprogram/utils/api.js

# 替换为ngrok URL
const API_BASE_URL = 'https://your-ngrok-url.ngrok.io'
```

### 2. 微信小程序开发者工具测试
```bash
# 在微信开发者工具中测试
# 1. 打开项目: miniprogram/
# 2. 修改合法域名: 开发设置 -> 服务器域名
# 3. 添加request合法域名: https://your-ngrok-url.ngrok.io
# 4. 重新编译小程序
```

## API配置指南

### 1. 阿里云Qwen API配置

#### 1.1 注册和认证
1. 访问阿里云官网：https://www.aliyun.com
2. 注册账号并完成实名认证
3. 登录阿里云控制台：https://account.aliyun.com

#### 1.2 获取API Key
1. 访问DashScope控制台：https://dashscope.console.aliyun.com
2. 点击「API-KEY管理」
3. 创建新的API Key
4. 复制生成的API Key

#### 1.3 开通服务
1. 在DashScope控制台左侧选择「服务开通管理」
2. 开通以下服务：
   - **通义千问大模型**：qwen-turbo/qwen-plus/qwen-max
   - **通义千问VL多模态模型**：qwen-vl-plus/qwen-vl-max
   - **通用文字识别**（可选）

#### 1.4 配置测试
```bash
# 测试阿里云API Key是否有效
curl -X POST "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation" \
  -H "Authorization: Bearer sk-8eed1a1999084dadb9cac1406ac9f433" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen-turbo",
    "input": {
      "messages": [
        {
          "role": "user",
          "content": "测试API连接"
        }
      ]
    },
    "parameters": {
      "max_tokens": 50
    }
  }'
```

#### 1.5 价格参考
- **qwen-turbo**：0.012元/1,000 tokens
- **qwen-plus**：0.024元/1,000 tokens  
- **qwen-vl-plus**：0.008元/1,000 tokens + 0.007元/张图片

### 2. 百度ERNIE-ViL API配置

#### 2.1 注册和认证
1. 访问百度智能云：https://ai.baidu.com
2. 注册账号并完成企业/个人认证
3. 登录控制台：https://console.bce.baidu.com

#### 2.2 创建应用
1. 进入「产品服务」→「图像识别」
2. 点击「创建应用」
3. 填写应用信息：
   - 应用名称：餐厅文案生成器
   - 应用描述：用于餐厅图片分析和文案生成
   - 接口选择：图像识别 → 图像理解高级版
4. 创建完成后获取：
   - **AppID**
   - **API Key** 
   - **Secret Key**

#### 2.3 开通服务
1. 在控制台选择「图像识别」
2. 找到「图像理解」服务
3. 点击「开通服务」
4. 设置每日调用上限（建议1000次/天）

#### 2.4 配置测试
```bash
# 获取Access Token
curl -X POST "https://aip.baidubce.com/oauth/2.0/token" \
  -d "grant_type=client_credentials&client_id=YOUR_BAIDU_API_KEY&client_secret=YOUR_BAIDU_SECRET_KEY"

# 使用Access Token测试图像理解
curl -X POST "https://aip.baidubce.com/rest/2.0/image-classify/v1/image-understanding?access_token=YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "image=$(base64 -w 0 uploads/test1.jpg)&question=请描述这张图片的内容"
```

#### 2.5 价格参考
- **图像理解**：0.005元/次
- **免费额度**：每日500次（个人开发者）

### 3. 环境变量配置

#### 3.1 配置.env文件
```bash
# 编辑.env文件
nano /home/hadoop/workspace/wordaigen/restaurant-wxapp/backend/.env

# 填入你的API密钥
QWEN_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
BAIDU_API_KEY=xxxxxxxxxxxxxxxxxxxx
BAIDU_SECRET_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# 选择主API（qwen或baidu）
PRIMARY_API=qwen
```

#### 3.2 验证配置
```bash
# 测试API配置
python -c "
from config import Config
print('QWEN_API_KEY:', '已配置' if Config.QWEN_API_KEY != 'your_qwen_api_key_here' else '未配置')
print('BAIDU_API_KEY:', '已配置' if Config.BAIDU_API_KEY != 'your_baidu_api_key_here' else '未配置')
print('PRIMARY_API:', Config.PRIMARY_API)
"
```

### 4. API故障转移测试

#### 4.1 测试主API故障转移
```bash
# 测试主API（阿里云）
curl -X POST http://localhost:5000/api/generate_ai \
  -H "Content-Type: application/json" \
  -d '{
    "platform": "xiaohongshu",
    "keywords": ["故障转移", "测试"]
  }'

# 模拟API故障（修改.env中的无效密钥）
# 观察是否自动切换到备用API
```

#### 4.2 测试API限制
```bash
# 检查API调用次数
python -c "
from cache_manager import cache_manager
from datetime import datetime
today = datetime.now().strftime('%Y-%m-%d')
count = cache_manager.get(f'restaurant:wxapp:api_calls:{today}')
print(f'今日API调用: {count or 0}/1000')
"
```

### 5. 预算管理建议

#### 5.1 成本控制
```bash
# 设置每日API限制
DAILY_API_LIMIT=500  # 建议开发环境限制

# 监控API使用
python -c "
from cache_manager import cache_manager
from datetime import datetime
import time

def monitor_api_usage():
    while True:
        today = datetime.now().strftime('%Y-%m-%d')
        count = cache_manager.get(f'restaurant:wxapp:api_calls:{today}') or 0
        print(f'[{datetime.now()}] API使用: {count}/1000')
        time.sleep(300)  # 每5分钟检查一次

monitor_api_usage()
"
```

#### 5.2 免费额度利用
- **阿里云**：新用户免费额度100万tokens
- **百度智能云**：个人开发者每日500次免费调用

## 性能测试
```bash
# 安装Apache Bench
sudo apt install apache2-utils  # Ubuntu/Debian
# 或
brew install apache2-utils  # macOS

# 并发测试图片上传
ab -n 10 -c 2 -p test-image.jpg -T 'multipart/form-data' http://localhost:5000/api/upload

# 并发测试AI文案生成
ab -n 50 -c 5 -T 'application/json' -p test-payload.json http://localhost:5000/api/generate_ai
```

### 2. 缓存性能测试
```bash
# 测试缓存命中率
python -c "
import time
from cache_manager import cache_manager

# 设置测试数据
key = 'perf_test'
data = {'message': 'performance test'}

# 测试缓存设置
start = time.time()
cache_manager.set(key, data)
set_time = time.time() - start

# 测试缓存获取
start = time.time()
result = cache_manager.get(key)
get_time = time.time() - start

print(f'缓存设置时间: {set_time:.4f}秒')
print(f'缓存获取时间: {get_time:.4f}秒')
print(f'缓存数据: {result}')
"
```

## 故障排除

### 1. Redis连接问题
```bash
# 检查Redis服务状态
sudo systemctl status redis-server

# 检查Redis端口
netstat -tlnp | grep 6379

# 检查Redis日志
sudo tail -f /var/log/redis/redis-server.log

# 重启Redis服务
sudo systemctl restart redis-server
```

### 2. API调用问题
```bash
# 检查API限制
python -c "
from cache_manager import cache_manager
from datetime import datetime
today = datetime.now().strftime('%Y-%m-%d')
count = cache_manager.get(f'restaurant:wxapp:api_calls:{today}')
limit = 1000
print(f'API使用: {count or 0}/{limit}')
"

# 重置API计数（测试用）
python -c "
from cache_manager import cache_manager
from datetime import datetime
today = datetime.now().strftime('%Y-%m-%d')
cache_manager.delete(f'restaurant:wxapp:api_calls:{today}')
print('API计数已重置')
"
```

### 3. 图片处理问题
```bash
# 检查图片目录权限
ls -la uploads/
chmod 755 uploads/

# 测试图片压缩
python -c "
from PIL import Image
import os
img = Image.new('RGB', (100, 100), color='red')
img.save('uploads/test.jpg')
print('测试图片已创建')
"
```

## 监控命令

### 1. 实时日志监控
```bash
# 监控后端日志
tail -f backend.log

# 监控ngrok日志
tail -f ngrok.log

# 监控Redis日志
sudo tail -f /var/log/redis/redis-server.log
```

### 2. 系统资源监控
```bash
# 查看系统资源
htop

# 查看Redis内存使用
redis-cli info memory

# 查看网络连接
netstat -tlnp | grep :5000
```

## 一键测试脚本

创建一键测试脚本：`test-all.sh`
```bash
#!/bin/bash
echo "🚀 开始全面测试..."

# 检查Redis连接
echo "🔍 检查Redis连接..."
redis-cli ping || exit 1

# 启动后端服务
echo "🔧 启动后端服务..."
python app.py &
SERVER_PID=$!
sleep 3

# 运行缓存测试
echo "🧪 测试缓存系统..."
python test_cache.py

# 测试API接口
echo "🔌 测试API接口..."
curl -s http://localhost:5000/api/upload -F "image=@uploads/test1.jpg"

# 清理
echo "🧹 清理测试环境..."
kill $SERVER_PID

echo "✅ 测试完成！"
```

赋予执行权限：
```bash
chmod +x test-all.sh
```