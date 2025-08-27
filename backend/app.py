import os
import json
import random
import requests
import base64
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime
import hashlib
from PIL import Image
import io
from cache_manager import cache_manager, CacheKeys
from config import Config
import sys
import logging


sys.stdout = sys.__stdout__
sys.stderr = sys.__stderr__

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# 增强CORS配置
from flask import make_response
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,Accept')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    response.headers.add('Access-Control-Allow-Credentials', 'true')
    return response

# 配置
UPLOAD_FOLDER = Config.UPLOAD_FOLDER
ALLOWED_EXTENSIONS = Config.ALLOWED_EXTENSIONS

# API配置
QWEN_API_KEY = Config.QWEN_API_KEY
QWEN_API_URL = Config.QWEN_API_URL
BAIDU_API_KEY = Config.BAIDU_API_KEY
BAIDU_SECRET_KEY = Config.BAIDU_SECRET_KEY
BAIDU_API_URL = Config.BAIDU_API_URL
PRIMARY_API = Config.PRIMARY_API
DAILY_API_LIMIT = Config.DAILY_API_LIMIT

# 确保目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def compress_image(image_path, max_width=Config.IMAGE_MAX_WIDTH, max_height=Config.IMAGE_MAX_HEIGHT, quality=Config.IMAGE_QUALITY):
    """压缩图片到指定尺寸和质量"""
    try:
        with Image.open(image_path) as img:
            # 转换为RGB模式（处理RGBA图片）
            if img.mode in ('RGBA', 'LA', 'P'):
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                rgb_img.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = rgb_img
            
            # 计算压缩比例
            width, height = img.size
            ratio = min(max_width/width, max_height/height, 1.0)
            
            if ratio < 1.0:
                new_width = int(width * ratio)
                new_height = int(height * ratio)
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # 保存压缩后的图片
            output_path = image_path.replace('.', '_compressed.')
            img.save(output_path, 'JPEG', quality=quality, optimize=True)
            return output_path
    except Exception as e:
        logger.error(f"图片压缩失败: {e}")
        return image_path

def image_to_base64(image_path):
    """将图片转换为base64"""
    try:
        with open(image_path, 'rb') as img_file:
            return base64.b64encode(img_file.read()).decode('utf-8')
    except Exception as e:
        logger.error(f"图片转base64失败: {e}")
        return None

def check_api_limit():
    """检查今日API调用次数"""
    today = datetime.now().strftime('%Y-%m-%d')
    key = CacheKeys.api_calls(today)
    current_calls = cache_manager.get(key) or 0
    return int(current_calls) < DAILY_API_LIMIT

def increment_api_call():
    """增加API调用计数"""
    today = datetime.now().strftime('%Y-%m-%d')
    key = CacheKeys.api_calls(today)
    cache_manager.incr(key, expire=86400)  # 24小时后过期

def get_baidu_access_token():
    """获取百度API访问令牌"""
    try:
        token_key = CacheKeys.baidu_token()
        cached_token = cache_manager.get(token_key)
        
        if cached_token:
            return cached_token
        
        url = f"https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": BAIDU_API_KEY,
            "client_secret": BAIDU_SECRET_KEY
        }
        
        response = requests.post(url, params=params)
        if response.status_code == 200:
            result = response.json()
            access_token = result.get("access_token")
            expires_in = result.get("expires_in", 2592000)  # 默认30天
            
            if access_token:
                cache_manager.set(token_key, access_token, expire=expires_in - 3600)  # 提前1小时过期
                return access_token
        
        return None
    except Exception as e:
        logger.error(f"获取百度访问令牌失败: {e}")
        return None

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """上传单张图片"""
    if 'image' not in request.files:
        return jsonify({'error': '没有上传文件'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # 压缩图片
        compressed_path = compress_image(filepath)
        
        # 返回完整的可访问URL
        return jsonify({
            'url': f'/api/uploads/{filename}',
            'filename': filename,
            'full_url': f'http://localhost:5000/api/uploads/{filename}'  # 开发环境完整URL
        })
    
    return jsonify({'error': '文件类型不支持'}), 400

@app.route('/api/upload_multiple', methods=['POST'])
def upload_multiple():
    """上传多张图片"""
    if 'images' not in request.files:
        return jsonify({'error': '没有上传文件'}), 400
    
    files = request.files.getlist('images')
    if not files or files[0].filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    uploaded_urls = []
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            
            # 压缩图片
            compressed_path = compress_image(filepath)
            
            uploaded_urls.append(f'/api/uploads/{filename}')
    
    return jsonify({
        'urls': uploaded_urls,
        'url': uploaded_urls[0] if uploaded_urls else None,  # 兼容前端期望单个URL
        'count': len(uploaded_urls)
    })

@app.route('/api/uploads/<filename>')
def uploaded_file(filename):
    """提供上传的图片"""
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/api/generate', methods=['POST'])
def generate_content():
    """生成文案（兼容旧版本）"""
    data = request.json
    platform = data.get('platform', 'xiaohongshu')
    keywords = data.get('keywords', [])
    
    try:
        content = simulate_ai_response(keywords, platform)
        return jsonify(content)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate_ai', methods=['POST'])
def generate_ai_content():
    """AI生成文案（新版，支持图片分析）"""
    data = request.json
    platform = data.get('platform', 'xiaohongshu')
    keywords = data.get('keywords', [])
    image_urls = data.get('image_urls', [])
    logger.info(111)
    # 检查API调用限制
    if not check_api_limit():
        return jsonify({'error': '今日API调用次数已达上限'}), 429
    
    # 生成缓存键
    logger.info(f"生成缓存键: {image_urls}, {keywords}, {platform}")
    cache_key = CacheKeys.content(image_urls, keywords, platform)
    
    # 检查缓存
    cached_result = cache_manager.get(cache_key)
    if cached_result:
        return jsonify(cached_result)
    
    try:
        # 分析图片内容
        image_analysis = ""
        if image_urls:
            image_analysis = analyze_images_with_fallback(image_urls)
        logger.info(f"image_analysis: {image_analysis}")
        
        # 生成文案，增加重试机制
        max_retries = 2
        content = None
        for attempt in range(max_retries):
            try:
                content = generate_content_with_ai(keywords, platform, image_analysis)
                break
            except Exception as e:
                logger.warning(f"文案生成尝试 {attempt + 1} 失败: {e}")
                if attempt == max_retries - 1:
                    raise e
                # 短暂延迟后重试
                import time
                time.sleep(0.5)
        
        # 缓存结果
        if content:
            cache_manager.set(cache_key, content)
            # 增加API调用计数
            increment_api_call()
            return jsonify(content)
        else:
            return jsonify({'error': '文案生成失败，请重试'}), 500
            
    except Exception as e:
        logger.error(f"文案生成异常: {e}")
        return jsonify({'error': '生成失败，请检查网络后重试'}), 500

def analyze_images_with_qwen(image_urls):
    """使用阿里云Qwen-VL-Plus分析图片内容"""
    try:
        # 构建图片分析提示词
        prompt = """请详细分析这些餐厅/美食图片，包括：
1. 主要菜品和食材识别
2. 餐厅环境和装修风格
3. 摆盘和视觉效果
4. 整体氛围和特色
5. 适合的消费场景

请用简洁的中文描述，重点突出视觉特色和亮点。"""
        
        # 准备图片数据
        images_content = []
        for url in image_urls[:3]:  # 限制最多3张图片，避免API费用过高
            # 从本地路径获取图片
            filename = url.split('/')[-1]
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.exists(filepath):
                base64_image = image_to_base64(filepath)
                if base64_image:
                    images_content.append({
                        "image": base64_image,
                        "min_pixels": 224*224,
                        "max_pixels": 1280*1280
                    })
        
        if not images_content:
            return "图片分析失败，将基于关键词生成文案"
        
        # 构建请求数据 - 修复阿里云Qwen API格式
        payload = {
            "model": "qwen-vl-plus",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img['image']}"}} 
                        for img in images_content
                    ] + [{"type": "text", "text": prompt}]
                }
            ],
            "max_tokens": 500,
            "temperature": 0.7
        }
        
        # 发送请求
        headers = {
            'Authorization': f'Bearer {QWEN_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        response = requests.post(QWEN_API_URL, json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            return result.get('choices', [{}])[0].get('message', {}).get('content', '图片分析完成')
        else:
            logger.error(f"Qwen API调用失败: {response.status_code}, {response.text}")
            return "图片分析服务暂时不可用"
            
    except Exception as e:
        logger.error(f"图片分析异常: {e}")
        return "图片分析失败，将基于关键词生成文案"

def analyze_images_with_baidu(image_urls):
    """使用百度ERNIE-ViL分析图片内容"""
    try:
        access_token = get_baidu_access_token()
        if not access_token:
            return "百度API认证失败"
        
        # 百度ERNIE-ViL只支持单张图片，选择第一张
        if not image_urls:
            return "无图片可供分析"
        
        filename = image_urls[0].split('/')[-1]
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        if not os.path.exists(filepath):
            return "图片文件不存在"
        
        base64_image = image_to_base64(filepath)
        if not base64_image:
            return "图片转码失败"
        
        # 构建请求数据
        url = f"{BAIDU_API_URL}?access_token={access_token}"
        data = {
            "image": base64_image,
            "question": """请详细分析这张餐厅/美食图片，包括：
1. 主要菜品和食材识别
2. 餐厅环境和装修风格
3. 摆盘和视觉效果
4. 整体氛围和特色
5. 适合的消费场景

请用简洁的中文描述，重点突出视觉特色和亮点。"""
        }
        
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        response = requests.post(url, data=data, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            if result.get("result"):
                return result["result"]
            else:
                return result.get("error_msg", "百度图片分析失败")
        else:
            logger.error(f"百度API调用失败: {response.status_code}, {response.text}")
            return "百度图片分析服务暂时不可用"
            
    except Exception as e:
        logger.error(f"百度图片分析异常: {e}")
        return "图片分析失败，将基于关键词生成文案"

def analyze_images_with_fallback(image_urls):
    """智能选择API进行图片分析，支持故障转移"""
    try:
        # 优先使用配置的API
        if PRIMARY_API == 'qwen':
            result = analyze_images_with_qwen(image_urls)
            if "失败" in result or "不可用" in result:
                logger.error("阿里云API失败，切换到百度API")
                result = analyze_images_with_baidu(image_urls)
            return result
        else:
            result = analyze_images_with_baidu(image_urls)
            if "失败" in result or "不可用" in result:
                logger.error("百度API失败，切换到阿里云API")
                result = analyze_images_with_qwen(image_urls)
            return result
            
    except Exception as e:
        logger.error(f"API选择异常: {e}")
        return "图片分析失败，将基于关键词生成文案"

def generate_content_with_ai(keywords, platform, image_analysis=""):
    """使用AI生成个性化文案"""
    try:
        # 构建提示词
        platform_style = {
            'xiaohongshu': {
                'tone': '活泼、年轻、有感染力，使用大量emoji',
                'style': '小红书风格，标题吸引眼球，内容分段清晰',
                'keywords': '姐妹、打卡、宝藏、冲、出片'
            },
            'meituan': {
                'tone': '客观、实用、简洁明了',
                'style': '美团评价风格，重点突出性价比',
                'keywords': '人均、性价比、推荐、适合'
            },
            'dianping': {
                'tone': '专业、中肯、有参考价值',
                'style': '大众点评风格，分类评价，给出综合建议',
                'keywords': '综合评分、推荐、总体'
            },
            'douyin': {
                'tone': '潮流、有趣、接地气',
                'style': '抖音文案风格，朗朗上口，易于传播',
                'keywords': '家人们、绝了、冲、安排'
            },
            'weibo': {
                'tone': '轻松、分享、日常化',
                'style': '微博分享风格，简洁有趣，带话题',
                'keywords': '分享、日常、美食、推荐'
            }
        }
        
        style_config = platform_style.get(platform, platform_style['xiaohongshu'])
        
        prompt = f"""基于以下信息生成{platform}平台的餐厅推荐文案：

关键词：{', '.join(keywords)}
图片分析：{image_analysis}

要求：
1. 语气：{style_config['tone']}
2. 风格：{style_config['style']}
3. 使用关键词：{style_config['keywords']}
4. 标题：15-25字，吸引眼球
5. 正文：80-150字，分段清晰，真实有感
6. 必须包含emoji和口语化表达
7. 避免过度营销，保持真实分享感

请直接返回JSON格式：{{"title": "标题", "content": "正文"}}"""

        # 调用AI生成文案 - 修复阿里云Qwen API格式
        payload = {
            "model": "qwen-turbo",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 800,
            "temperature": 0.8
        }
        
        headers = {
            'Authorization': f'Bearer {QWEN_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        response = requests.post(QWEN_API_URL,json=payload,headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            content = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            
            # 解析JSON响应
            try:
                # 清理可能的markdown格式
                content = content.strip()
                if content.startswith('```json'):
                    content = content[7:-3]
                elif content.startswith('```'):
                    content = content[3:-3]
                
                parsed = json.loads(content)
                return {
                    'title': parsed.get('title', '美味推荐'),
                    'content': parsed.get('content', '这家餐厅真的很好吃！')
                }
            except:
                # 如果解析失败，使用备用模板
                return generate_fallback_content(keywords, platform, image_analysis)
        else:
            return generate_fallback_content(keywords, platform, image_analysis)
            
    except Exception as e:
        logger.error(f"AI文案生成异常: {e}")
        return generate_fallback_content(keywords, platform, image_analysis)

def generate_fallback_content(keywords, platform, image_analysis=""):
    """备用文案生成（当AI服务不可用时）"""
    if len(keywords) < 3:
        keywords = keywords + ['特色', '推荐', '必吃']
    
    # 根据图片分析调整关键词
    if "火锅" in image_analysis or "麻辣" in image_analysis:
        keywords = ["麻辣鲜香", "火锅"]
    elif "甜品" in image_analysis or "蛋糕" in image_analysis:
        keywords = ["颜值在线", "甜品控"]
    elif "烧烤" in image_analysis or "烤肉" in image_analysis:
        keywords = ["炭火烤制", "肉质鲜嫩"]
    
    enhanced_templates = {
        'xiaohongshu': {
            'title': f"🔥{keywords[0]}到爆！这家{keywords[1]}我不允许还有人不知道！",
            'content': f"姐妹们！今天发现了一家超级{keywords[1]}的店！\n\n"
                       f"✨环境真的{keywords[2]}，每个角落都超出片！\n"
                       f"🍽️菜品{keywords[0]}，每一口都是惊喜！\n"
                       f"💰价格超实惠，学生党也能放心冲！\n\n"
                       f"📍地址在最后一张图！\n"
                       f"🙋‍♀️快约上闺蜜一起冲！"
        },
        'meituan': {
            'title': f"人均50元吃到{keywords[0]}，性价比太高了！",
            'content': f"今天来打卡这家{keywords[1]}的店，整体体验不错！\n\n"
                       f"🏪环境：{keywords[2]}，干净整洁\n"
                       f"🥘口味：{keywords[0]}，很合我口味\n"
                       f"💰性价比：超高，分量足\n\n"
                       f"适合朋友聚餐，推荐尝试！"
        },
        'dianping': {
            'title': f"{keywords[0]}正宗，值得二刷的店！",
            'content': f"综合评分：4.5/5\n\n"
                       f"🔸环境：{keywords[2]}，氛围不错\n"
                       f"🔸服务：热情周到，响应及时\n"
                       f"🔸口味：{keywords[0]}，{keywords[1]}\n"
                       f"🔸性价比：很高\n\n"
                       f"总的来说是一家值得推荐的店！"
        },
        'douyin': {
            'title': f"家人们谁懂啊！这家{keywords[1]}真的绝了！",
            'content': f"真的被这家店惊艳到了！\n\n"
                       f"🍽️{keywords[0]}的味道太上头了！\n"
                       f"📸环境出片率100%，随手一拍就是大片！\n"
                       f"💰价格良心到哭！\n\n"
                       f"姐妹们冲就对了！"
        },
        'weibo': {
            'title': f"分享今日份{keywords[0]}的快乐！",
            'content': f"今日份美食分享\n\n"
                       f"这家店的{keywords[1]}真的太{keywords[0]}了！\n"
                       f"环境也很{keywords[2]}，很适合拍照打卡～\n"
                       f"推荐给同样爱吃的小伙伴们！"
        }
    }
    
    return enhanced_templates.get(platform, enhanced_templates['xiaohongshu'])

def simulate_ai_response(keywords, platform):
    """模拟AI回复（保持向后兼容）"""
    return generate_fallback_content(keywords, platform)

if __name__ == '__main__':
    import os
    os.environ['PYTHONUNBUFFERED'] = '1'
    app.run(debug=True, host='0.0.0.0', port=5000)