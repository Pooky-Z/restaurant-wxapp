import redis
import json
import hashlib
from config import Config

class CacheManager:
    """Redis缓存管理器"""
    
    def __init__(self):
        self.enabled = Config.REDIS_ENABLED
        self.client = None
        
        if self.enabled:
            try:
                self.client = redis.Redis(**Config.get_redis_config())
                self.client.ping()
                print("✅ Redis缓存已启用")
            except redis.ConnectionError as e:
                print(f"❌ Redis连接失败: {e}")
                print("⚠️  缓存功能已禁用，将继续使用API调用")
                self.enabled = False
            except Exception as e:
                print(f"❌ Redis初始化失败: {e}")
                self.enabled = False
    
    def generate_cache_key(self, prefix, *args):
        """生成缓存键名"""
        content = "_".join(str(arg) for arg in args if arg is not None)
        content_hash = hashlib.md5(content.encode()).hexdigest()
        return f"restaurant:wxapp:{prefix}:{content_hash}"
    
    def get(self, key):
        """获取缓存数据"""
        if not self.enabled or not self.client:
            return None
        try:
            value = self.client.get(key)
            return json.loads(value) if value else None
        except Exception as e:
            print(f"⚠️  获取缓存失败: {e}")
            return None
    
    def set(self, key, value, expire=None):
        """设置缓存数据"""
        if not self.enabled or not self.client:
            return False
        try:
            expire_time = expire or Config.CACHE_EXPIRE_TIME
            self.client.setex(key, expire_time, json.dumps(value))
            return True
        except Exception as e:
            print(f"⚠️  设置缓存失败: {e}")
            return False
    
    def delete(self, key):
        """删除缓存数据"""
        if not self.enabled or not self.client:
            return False
        try:
            self.client.delete(key)
            return True
        except Exception as e:
            print(f"⚠️  删除缓存失败: {e}")
            return False
    
    def exists(self, key):
        """检查键是否存在"""
        if not self.enabled or not self.client:
            return False
        try:
            return self.client.exists(key)
        except Exception as e:
            print(f"⚠️  检查缓存失败: {e}")
            return False
    
    def incr(self, key, expire=None):
        """增加计数器"""
        if not self.enabled or not self.client:
            return 0
        try:
            count = self.client.incr(key)
            if expire and count == 1:
                self.client.expire(key, expire)
            return count
        except Exception as e:
            print(f"⚠️  计数器操作失败: {e}")
            return 0
    
    def get_ttl(self, key):
        """获取键的剩余过期时间"""
        if not self.enabled or not self.client:
            return -1
        try:
            return self.client.ttl(key)
        except Exception as e:
            print(f"⚠️  获取TTL失败: {e}")
            return -1
    
    def flush_all(self):
        """清空所有缓存（谨慎使用）"""
        if not self.enabled or not self.client:
            return False
        try:
            self.client.flushdb()
            print("🗑️  已清空所有缓存")
            return True
        except Exception as e:
            print(f"⚠️  清空缓存失败: {e}")
            return False
    
    def get_stats(self):
        """获取缓存统计信息"""
        if not self.enabled or not self.client:
            return {}
        try:
            info = self.client.info()
            return {
                'enabled': True,
                'connected': True,
                'keys_count': self.client.dbsize(),
                'used_memory': info.get('used_memory_human', 'N/A'),
                'uptime': info.get('uptime_in_seconds', 0),
                'hits': info.get('keyspace_hits', 0),
                'misses': info.get('keyspace_misses', 0)
            }
        except Exception as e:
            print(f"⚠️  获取缓存统计失败: {e}")
            return {'enabled': False, 'connected': False, 'error': str(e)}

# 全局缓存管理器实例
cache_manager = CacheManager()

# 缓存键名生成工具
class CacheKeys:
    """缓存键名工具类"""
    
    @staticmethod
    def content(image_urls, keywords, platform):
        """文案内容缓存键"""
        return cache_manager.generate_cache_key(
            "content",
            sorted(image_urls) if image_urls else "",
            sorted(keywords) if keywords else "",
            platform
        )
    
    @staticmethod
    def image_analysis(image_urls):
        """图片分析结果缓存键"""
        return cache_manager.generate_cache_key(
            "analysis", 
            sorted(image_urls) if image_urls else ""
        )
    
    @staticmethod
    def api_calls(date_str):
        """API调用次数缓存键"""
        return f"restaurant:wxapp:api_calls:{date_str}"
    
    @staticmethod
    def baidu_token():
        """百度API访问令牌缓存键"""
        return "restaurant:wxapp:baidu_access_token"
    
    @staticmethod
    def user_quota(user_id):
        """用户配额缓存键"""
        return f"restaurant:wxapp:user_quota:{user_id}"