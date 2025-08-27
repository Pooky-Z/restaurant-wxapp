#!/usr/bin/env python3
"""
Redis缓存系统测试脚本
"""

import os
import sys
import json
from datetime import datetime
from cache_manager import cache_manager, CacheKeys
from config import Config

def test_redis_connection():
    """测试Redis连接"""
    print("🔍 测试Redis连接...")
    
    stats = cache_manager.get_stats()
    if stats.get('connected'):
        print("✅ Redis连接成功")
        print(f"📊 缓存统计: {stats}")
        return True
    else:
        print("❌ Redis连接失败")
        if stats.get('error'):
            print(f"🚨 错误信息: {stats['error']}")
        return False

def test_cache_operations():
    """测试缓存操作"""
    print("\n🔍 测试缓存操作...")
    
    test_key = "test:cache:verification"
    test_data = {
        "message": "测试数据",
        "timestamp": datetime.now().isoformat(),
        "test": True
    }
    
    # 测试设置缓存
    success = cache_manager.set(test_key, test_data, expire=60)  # 60秒过期
    if success:
        print("✅ 缓存设置成功")
    else:
        print("❌ 缓存设置失败")
        return False
    
    # 测试获取缓存
    cached_data = cache_manager.get(test_key)
    if cached_data and cached_data.get("test") == True:
        print("✅ 缓存获取成功")
        print(f"📄 缓存内容: {cached_data}")
    else:
        print("❌ 缓存获取失败")
        return False
    
    # 测试缓存存在检查
    exists = cache_manager.exists(test_key)
    if exists:
        print("✅ 缓存存在检查成功")
    else:
        print("❌ 缓存存在检查失败")
    
    # 测试缓存TTL
    ttl = cache_manager.get_ttl(test_key)
    if ttl > 0:
        print(f"✅ 缓存TTL: {ttl}秒")
    else:
        print("⚠️  无法获取缓存TTL")
    
    # 测试删除缓存
    deleted = cache_manager.delete(test_key)
    if deleted:
        print("✅ 缓存删除成功")
    else:
        print("❌ 缓存删除失败")
    
    return True

def test_cache_keys():
    """测试缓存键名生成"""
    print("\n🔍 测试缓存键名生成...")
    
    # 测试文案缓存键
    image_urls = ["image1.jpg", "image2.jpg"]
    keywords = ["火锅", "麻辣", "特色"]
    platform = "xiaohongshu"
    
    content_key = CacheKeys.content(image_urls, keywords, platform)
    print(f"📍 文案缓存键: {content_key}")
    
    # 测试图片分析缓存键
    analysis_key = CacheKeys.image_analysis(image_urls)
    print(f"📍 图片分析缓存键: {analysis_key}")
    
    # 测试API调用缓存键
    today = datetime.now().strftime('%Y-%m-%d')
    api_key = CacheKeys.api_calls(today)
    print(f"📍 API调用缓存键: {api_key}")
    
    return True

def test_counters():
    """测试计数器功能"""
    print("\n🔍 测试计数器功能...")
    
    counter_key = "test:counter"
    
    # 重置计数器
    cache_manager.delete(counter_key)
    
    # 测试递增
    count1 = cache_manager.incr(counter_key)
    count2 = cache_manager.incr(counter_key)
    count3 = cache_manager.incr(counter_key, expire=300)  # 5分钟过期
    
    if count1 == 1 and count2 == 2 and count3 == 3:
        print("✅ 计数器功能正常")
        print(f"📊 计数器值: {count3}")
    else:
        print("❌ 计数器功能异常")
        return False
    
    # 测试TTL
    ttl = cache_manager.get_ttl(counter_key)
    if ttl > 0:
        print(f"✅ 计数器TTL: {ttl}秒")
    else:
        print("⚠️  无法获取计数器TTL")
    
    return True

def test_real_scenario():
    """测试真实场景"""
    print("\n🔍 测试真实场景...")
    
    # 模拟真实数据
    test_data = {
        "title": "🔥麻辣鲜香到爆！这家火锅店我不允许还有人不知道！",
        "content": "姐妹们！今天发现了一家超级好吃的火锅店！\n\n✨环境真的太棒了，每个角落都超出片！\n🍽️菜品麻辣鲜香，每一口都是惊喜！\n💰价格超实惠，学生党也能放心冲！\n\n📍地址在最后一张图！\n🙋‍♀️快约上闺蜜一起冲！",
        "platform": "xiaohongshu",
        "keywords": ["火锅", "麻辣", "特色"],
        "image_urls": ["test1.jpg", "test2.jpg"],
        "timestamp": datetime.now().isoformat()
    }
    
    # 生成缓存键
    cache_key = CacheKeys.content(
        test_data["image_urls"], 
        test_data["keywords"], 
        test_data["platform"]
    )
    
    # 设置缓存
    success = cache_manager.set(cache_key, test_data, expire=300)
    if success:
        print("✅ 真实场景缓存设置成功")
        
        # 获取缓存
        cached = cache_manager.get(cache_key)
        if cached and cached.get("title") == test_data["title"]:
            print("✅ 真实场景缓存获取成功")
        else:
            print("❌ 真实场景缓存获取失败")
            return False
    else:
        print("❌ 真实场景缓存设置失败")
        return False
    
    return True

def test_configuration():
    """测试配置"""
    print("\n🔍 测试配置...")
    
    print(f"📊 Redis启用状态: {Config.REDIS_ENABLED}")
    print(f"🔗 Redis主机: {Config.REDIS_HOST}:{Config.REDIS_PORT}")
    print(f"⏱️  缓存过期时间: {Config.CACHE_EXPIRE_TIME}秒")
    print(f"📈 API限制: {Config.DAILY_API_LIMIT}次/天")
    print(f"🤖 主API: {Config.PRIMARY_API}")
    
    return True

def main():
    """主测试函数"""
    print("🚀 Redis缓存系统测试开始")
    print("=" * 50)
    
    # 测试配置
    test_configuration()
    
    # 测试Redis连接
    if not test_redis_connection():
        print("\n❌ Redis连接失败，跳过后续测试")
        return 1
    
    # 测试缓存操作
    if not test_cache_operations():
        print("\n❌ 缓存操作失败")
        return 1
    
    # 测试缓存键名
    test_cache_keys()
    
    # 测试计数器
    test_counters()
    
    # 测试真实场景
    test_real_scenario()
    
    print("\n" + "=" * 50)
    print("✅ 所有测试完成！")
    print("📝 缓存系统已就绪")
    
    return 0

if __name__ == "__main__":
    exit(main())