# Redis缓存系统配置指南

## 1. Redis安装指南

### Ubuntu/Debian系统
```bash
# 更新软件包列表
sudo apt update

# 安装Redis
sudo apt install redis-server

# 启动Redis服务
sudo systemctl start redis-server

# 设置开机自启
sudo systemctl enable redis-server

# 检查Redis状态
sudo systemctl status redis-server
```

### CentOS/RHEL系统
```bash
# 安装EPEL仓库
sudo yum install epel-release

# 安装Redis
sudo yum install redis

# 启动Redis服务
sudo systemctl start redis

# 设置开机自启
sudo systemctl enable redis

# 检查Redis状态
sudo systemctl status redis
```

### macOS系统
```bash
# 使用Homebrew安装
brew install redis

# 启动Redis服务
brew services start redis

# 检查Redis状态
brew services info redis
```

### Windows系统
1. 下载Windows版Redis：https://github.com/microsoftarchive/redis/releases
2. 解压到指定目录
3. 运行 `redis-server.exe` 启动服务
4. 或者使用Windows服务方式安装

## 2. Redis配置说明

### 基本配置
Redis配置文件通常位于：
- Linux: `/etc/redis/redis.conf`
- macOS: `/usr/local/etc/redis.conf`
- Windows: 安装目录下的 `redis.windows.conf`

### 常用配置项
```conf
# 绑定IP地址（默认127.0.0.1）
bind 127.0.0.1

# 监听端口（默认6379）
port 6379

# 设置密码（可选）
requirepass your_redis_password

# 最大内存限制（根据需求设置）
maxmemory 256mb

# 内存淘汰策略
maxmemory-policy allkeys-lru

# 持久化配置
save 900 1
save 300 10
save 60 10000
```

### 测试Redis连接
```bash
# 启动Redis客户端
redis-cli

# 测试连接
ping
# 返回: PONG

# 设置测试键值
set test "Hello Redis"

# 获取测试值
get test

# 退出客户端
exit
```

## 3. Python Redis客户端安装

```bash
# 安装redis-py库
pip install redis

# 或者使用requirements.txt
pip install -r requirements.txt
```

## 4. 缓存系统设计

### 缓存策略
- **键名格式**: `restaurant:wxapp:{功能}:{唯一标识}`
- **过期时间**: 24小时（86400秒）
- **缓存内容**: AI生成的文案、图片分析结果

### 缓存键名规范
```python
# 文案缓存
restaurant:wxapp:copy:{image_hash}

# 图片分析缓存
restaurant:wxapp:analysis:{image_hash}

# 用户API调用次数
restaurant:wxapp:quota:{user_id}

# 平台风格文案缓存
restaurant:wxapp:platform:{platform}:{image_hash}
```

## 5. 项目中Redis配置

### requirements.txt添加
```txt
redis==4.6.0
```

### 配置文件（config.py）
```python
import os

# Redis配置
REDIS_CONFIG = {
    'host': os.getenv('REDIS_HOST', 'localhost'),
    'port': int(os.getenv('REDIS_PORT', 6379)),
    'password': os.getenv('REDIS_PASSWORD', None),
    'db': int(os.getenv('REDIS_DB', 0)),
    'decode_responses': True
}

# 缓存开关
CACHE_ENABLED = os.getenv('CACHE_ENABLED', 'true').lower() == 'true'

# 缓存过期时间（秒）
CACHE_EXPIRE_TIME = 86400  # 24小时
```

### 缓存工具类（cache_utils.py）
```python
import redis
import hashlib
import json
from config import REDIS_CONFIG, CACHE_ENABLED, CACHE_EXPIRE_TIME

class CacheManager:
    def __init__(self):
        self.redis_client = None
        if CACHE_ENABLED:
            try:
                self.redis_client = redis.Redis(**REDIS_CONFIG)
                self.redis_client.ping()
            except redis.ConnectionError:
                print("Redis连接失败，缓存功能已禁用")
                self.redis_client = None
    
    def generate_cache_key(self, prefix, content):
        """生成缓存键名"""
        content_hash = hashlib.md5(content.encode()).hexdigest()
        return f"restaurant:wxapp:{prefix}:{content_hash}"
    
    def get(self, key):
        """获取缓存数据"""
        if not self.redis_client:
            return None
        try:
            value = self.redis_client.get(key)
            return json.loads(value) if value else None
        except Exception as e:
            print(f"获取缓存失败: {e}")
            return None
    
    def set(self, key, value, expire=CACHE_EXPIRE_TIME):
        """设置缓存数据"""
        if not self.redis_client:
            return False
        try:
            self.redis_client.setex(key, expire, json.dumps(value))
            return True
        except Exception as e:
            print(f"设置缓存失败: {e}")
            return False
    
    def delete(self, key):
        """删除缓存数据"""
        if not self.redis_client:
            return False
        try:
            self.redis_client.delete(key)
            return True
        except Exception as e:
            print(f"删除缓存失败: {e}")
            return False
    
    def exists(self, key):
        """检查键是否存在"""
        if not self.redis_client:
            return False
        try:
            return self.redis_client.exists(key)
        except Exception as e:
            print(f"检查缓存失败: {e}")
            return False

# 全局缓存管理器实例
cache_manager = CacheManager()
```

## 6. 使用示例

### 基本使用
```python
from cache_utils import cache_manager

# 设置缓存
cache_manager.set("test_key", {"result": "Hello World"})

# 获取缓存
result = cache_manager.get("test_key")
print(result)  # 输出: {'result': 'Hello World'}

# 检查缓存是否存在
if cache_manager.exists("test_key"):
    print("缓存存在")

# 删除缓存
cache_manager.delete("test_key")
```

### 在文案生成中的使用
```python
# 生成缓存键
image_hash = hashlib.md5(image_content).hexdigest()
cache_key = f"restaurant:wxapp:copy:{image_hash}"

# 检查缓存
cached_result = cache_manager.get(cache_key)
if cached_result:
    return cached_result

# 调用AI API生成文案
ai_result = call_ai_api(image_content)

# 缓存结果
cache_manager.set(cache_key, ai_result)

return ai_result
```

## 7. 故障排除

### 常见问题

#### Redis连接失败
```bash
# 检查Redis服务状态
sudo systemctl status redis-server

# 重启Redis服务
sudo systemctl restart redis-server

# 检查端口是否监听
netstat -tlnp | grep 6379

# 检查防火墙设置
sudo ufw status
```

#### 内存不足
```bash
# 查看Redis内存使用
redis-cli info memory

# 清理所有缓存
redis-cli FLUSHALL

# 设置最大内存限制
redis-cli config set maxmemory 256mb
```

#### 权限问题
```bash
# 检查Redis日志
sudo tail -f /var/log/redis/redis-server.log

# 检查文件权限
sudo chown redis:redis /var/lib/redis/
sudo chmod 755 /var/lib/redis/
```

## 8. 性能优化建议

1. **内存优化**: 根据实际需求设置合理的maxmemory限制
2. **键名设计**: 使用有意义的键名前缀，便于管理
3. **过期策略**: 合理设置过期时间，避免内存浪费
4. **批量操作**: 使用pipeline批量操作减少网络开销
5. **监控**: 定期检查Redis性能指标

## 9. 安全建议

1. **密码保护**: 生产环境务必设置密码
2. **网络安全**: 绑定内网IP，避免外网访问
3. **权限控制**: 使用非root用户运行Redis服务
4. **备份策略**: 定期备份Redis数据
5. **更新维护**: 及时更新Redis到最新稳定版本