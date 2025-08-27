// 获取应用实例
const app = getApp()

Page({
  data: {
    imageUrls: [],
    keywords: [],
    selectedKeywords: [],
    selectedPlatform: 'xiaohongshu',
    title: '',
    content: '',
    loading: false,
    platforms: [
      { name: '小红书', value: 'xiaohongshu' },
      { name: '美团', value: 'meituan' },
      { name: '大众点评', value: 'dianping' },
      { name: '抖音', value: 'douyin' },
    ]
  },

  onLoad() {
    this.refreshKeywords()
  },

  // 选择多张图片
  chooseImages() {
    const remainingSlots = 9 - this.data.imageUrls.length
    if (remainingSlots <= 0) {
      wx.showToast({
        title: '最多只能选9张哦',
        icon: 'none'
      })
      return
    }

    wx.chooseImage({
      count: remainingSlots,
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePaths = res.tempFilePaths
        this.uploadMultipleImages(tempFilePaths)
      }
    })
  },

  // 批量上传图片
  async uploadMultipleImages(filePaths) {
    wx.showLoading({
      title: '上传中...'
    })

    const uploadPromises = filePaths.map(filePath => {
      return new Promise((resolve, reject) => {
        wx.uploadFile({
          url: `${app.globalData.baseUrl}/api/upload`,
          filePath: filePath,
          name: 'image',  // 改为单文件上传，字段名与后端匹配
          success: (uploadRes) => {
            try {
              const data = JSON.parse(uploadRes.data)
              // 优先使用返回的完整URL，如果没有则拼接
              const imageUrl = data.full_url || `${app.globalData.baseUrl}${data.url}`
              resolve(imageUrl)
            } catch (e) {
              console.error('解析上传响应失败:', e)
              reject(e)
            }
          },
          fail: (error) => {
            console.error('上传失败:', error)
            reject(error)
          }
        })
      })
    })

    try {
      const uploadedUrls = await Promise.all(uploadPromises)
      const newImageUrls = [...this.data.imageUrls, ...uploadedUrls]
      
      this.setData({
        imageUrls: newImageUrls
      })
      
      wx.showToast({
        title: `已上传${uploadedUrls.length}张图片`,
        icon: 'success'
      })
    } catch (error) {
      console.error('批量上传错误:', error)
      wx.showToast({
        title: '部分图片上传失败',
        icon: 'error'
      })
    } finally {
      wx.hideLoading()
    }
  },

  // 移除单张图片
  removeImage(e) {
    const index = e.currentTarget.dataset.index
    const imageUrls = this.data.imageUrls
    imageUrls.splice(index, 1)
    
    this.setData({
      imageUrls: imageUrls
    })
  },

  // 刷新关键词
  refreshKeywords() {
    const allKeywords = [
      '麻辣鲜香', '正宗川味', '价格实惠', '分量十足', '环境干净', '服务热情',
      '回头客多', '下饭神器', '港风十足', '茶餐厅经典', '菠萝包酥脆', '丝袜奶茶',
      '鸳鸯奶茶', '怀旧装修', '拍照打卡', '性价比高', '浓郁骨汤', '手工面条',
      '溏心蛋', '叉烧软嫩', '日式装修', '深夜食堂', '一人食', '治愈系',
      '肉质鲜嫩', '小菜丰富', '生菜包肉', '韩国欧巴', '炭火烤制', '聚会首选',
      '米酒配肉', '韩剧同款', '串串种类多', '蘸料丰富', '冰粉解辣', '氛围热烈',
      '朋友聚餐', '深夜营业', '巴适得很', '环境优雅', '摆盘精美', '牛排鲜嫩',
      '红酒搭配', '约会圣地', '服务周到', '氛围浪漫', '仪式感满满', '浓油赤酱',
      '上海味道', '红烧肉肥而不腻', '生煎包酥脆', '老字号', '家常味道', '怀旧风',
      '本地人推荐', '低卡健康', '食材新鲜', '颜值在线', '轻食主义', '健身首选',
      '清爽解腻', '拍照好看', '营养均衡'
    ]

    const shuffled = allKeywords.sort(() => 0.5 - Math.random())
    const selectedKeywords = shuffled.slice(0, 8).map(text => ({ text, selected: false }))

    this.setData({
      keywords: selectedKeywords,
      selectedKeywords: []
    })
  },

  // 切换关键词选择
  toggleKeyword(e) {
    const index = e.currentTarget.dataset.index
    const keywords = this.data.keywords
    const keyword = keywords[index]
    
    keyword.selected = !keyword.selected
    
    const selectedKeywords = keywords
      .filter(item => item.selected)
      .map(item => item.text)

    this.setData({
      keywords,
      selectedKeywords
    })
  },

  // 改变平台
  changePlatform(e) {
    this.setData({
      selectedPlatform: e.detail.value
    })
  },

  // 生成文案（口语化版本）
  async generateContent() {
    if (this.data.selectedKeywords.length === 0) {
      wx.showToast({
        title: '请选择几个关键词',
        icon: 'none'
      })
      return
    }

    if (this.data.imageUrls.length === 0) {
      wx.showToast({
        title: '拍几张照片会更棒哦！',
        icon: 'none'
      })
    }

    this.setData({ loading: true })

    try {
      const result = await this.makeRequestWithRetry()
      
      if (result.title && result.content) {
        this.setData({
          title: result.title,
          content: result.content
        })
        
        // 保存到历史记录
        this.saveToHistory(result.title, result.content)
        
        wx.showToast({
          title: '文案生成好啦！',
          icon: 'success'
        })
      } else {
        throw new Error('生成内容格式错误')
      }
    } catch (error) {
      console.error('文案生成失败:', error)
      
      // 更友好的错误提示
      if (error.message === '网络不可用') {
        wx.showToast({
          title: '请检查网络连接',
          icon: 'none',
          duration: 2000
        })
      } else {
        wx.showToast({
          title: '网络开小差了，稍后再试~',
          icon: 'error'
        })
      }
    } finally {
      this.setData({ loading: false })
    }
  },

  // 带重试机制的网络请求
  async makeRequestWithRetry(maxRetries = 2) {
    let lastError = null
    
    for (let attempt = 1; attempt <= maxRetries; attempt++) {
      try {
        // 检查网络状态
        await this.checkNetworkStatus()
        
        const res = await this.makeSingleRequest()
        
        if (res.data && res.data.title && res.data.content) {
          return res.data
        } else if (res.data && res.data.error) {
          throw new Error(res.data.error)
        } else {
          throw new Error('未知错误')
        }
      } catch (error) {
        lastError = error
        console.warn(`文案生成尝试 ${attempt}/${maxRetries} 失败:`, error)
        
        if (attempt < maxRetries) {
          // 静默重试，不显示额外提示，避免用户困扰
          await new Promise(resolve => setTimeout(resolve, 1000))
        }
      }
    }
    
    throw lastError
  },

  // 单次网络请求
  makeSingleRequest() {
    return new Promise((resolve, reject) => {
      wx.request({
        url: `${app.globalData.baseUrl}/api/generate_ai`,
        method: 'POST',
        data: {
          keywords: this.data.selectedKeywords,
          platform: this.data.selectedPlatform,
          image_urls: this.data.imageUrls,
          image_count: this.data.imageUrls.length
        },
        header: {
          'content-type': 'application/json'
        },
        timeout: 30000, // 30秒超时
        success: resolve,
        fail: reject
      })
    })
  },

  // 检查网络状态
  async checkNetworkStatus() {
    return new Promise((resolve, reject) => {
      wx.getNetworkType({
        success: (res) => {
          if (res.networkType === 'none') {
            reject(new Error('网络不可用'))
          } else {
            resolve()
          }
        },
        fail: () => {
          reject(new Error('无法检测网络状态'))
        }
      })
    })
  },

  // 复制标题
  copyTitle() {
    wx.setClipboardData({
      data: this.data.title,
      success: () => {
        wx.showToast({
          title: '标题已复制',
          icon: 'success'
        })
      }
    })
  },

  // 复制正文
  copyContent() {
    wx.setClipboardData({
      data: this.data.content,
      success: () => {
        wx.showToast({
          title: '正文已复制',
          icon: 'success'
        })
      }
    })
  },

  // 保存到历史记录
  saveToHistory(title, content) {
    try {
      const platformMap = {
        'xiaohongshu': '小红书',
        'meituan': '美团',
        'dianping': '大众点评',
        'douyin': '抖音',
      }
      
      const historyItem = {
        title,
        content,
        keywords: [...this.data.selectedKeywords],
        platform: this.data.selectedPlatform,
        platformText: platformMap[this.data.selectedPlatform] || this.data.selectedPlatform,
        imageUrls: [...this.data.imageUrls],
        imageCount: this.data.imageUrls.length,
        timestamp: Date.now(),
        date: new Date().toLocaleString('zh-CN')
      }
      
      // 获取现有历史记录
      let history = wx.getStorageSync('history') || []
      
      // 添加到开头
      history.unshift(historyItem)
      
      // 最多保存50条记录
      if (history.length > 50) {
        history = history.slice(0, 50)
      }
      
      wx.setStorageSync('history', history)
      
    } catch (error) {
      console.error('保存历史记录失败:', error)
    }
  }
})