import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """应用配置类"""
    
    # Flask配置
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # 允许的文件类型
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # Redis配置
    REDIS_ENABLED = os.getenv('REDIS_ENABLED', 'true').lower() == 'true'
    REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
    REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)
    REDIS_DB = int(os.getenv('REDIS_DB', 0))
    
    # 缓存配置
    CACHE_EXPIRE_TIME = int(os.getenv('CACHE_EXPIRE_TIME', 86400))  # 24小时
    
    # API配置
    DAILY_API_LIMIT = int(os.getenv('DAILY_API_LIMIT', 1000))
    
    # 阿里云Qwen配置
    QWEN_API_KEY = os.getenv('QWEN_API_KEY', 'your_qwen_api_key')
    QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
    
    # 百度ERNIE-ViL配置
    BAIDU_API_KEY = os.getenv('BAIDU_API_KEY', 'your_baidu_api_key')
    BAIDU_SECRET_KEY = os.getenv('BAIDU_SECRET_KEY', 'your_baidu_secret_key')
    BAIDU_API_URL = "https://aip.baidubce.com/rest/2.0/image-classify/v1/image-understanding"
    
    # 主API选择
    PRIMARY_API = os.getenv('PRIMARY_API', 'qwen')  # qwen 或 baidu
    
    # 图片压缩配置
    IMAGE_MAX_WIDTH = int(os.getenv('IMAGE_MAX_WIDTH', 1080))
    IMAGE_MAX_HEIGHT = int(os.getenv('IMAGE_MAX_HEIGHT', 1080))
    IMAGE_QUALITY = int(os.getenv('IMAGE_QUALITY', 85))
    
    # ngrok配置
    NGROK_URL = os.getenv('NGROK_URL', '')  # 开发环境使用
    
    @classmethod
    def get_redis_config(cls):
        """获取Redis配置"""
        return {
            'host': cls.REDIS_HOST,
            'port': cls.REDIS_PORT,
            'password': cls.REDIS_PASSWORD,
            'db': cls.REDIS_DB,
            'decode_responses': True
        }
    
    @classmethod
    def is_dev_mode(cls):
        """是否为开发模式"""
        return os.getenv('FLASK_ENV', 'development') == 'development'