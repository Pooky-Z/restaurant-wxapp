App({
  onLaunch() {
    console.log('小程序启动')
    // 检查更新
    const updateManager = wx.getUpdateManager()
    updateManager.onCheckForUpdate(function (res) {
      if (res.hasUpdate) {
        updateManager.onUpdateReady(function () {
          wx.showModal({
            title: '更新提示',
            content: '新版本已经准备好，是否重启应用？',
            success(res) {
              if (res.confirm) {
                updateManager.applyUpdate()
              }
            }
          })
        })
      }
    })
    
    // 自动检测服务器地址
    this.detectServerUrl()
  },

  detectServerUrl() {
    // 尝试多个可能的地址
    const possibleUrls = [
      'http://192.168.0.100:5000',
      'http://192.168.1.100:5000',
      'http://192.168.31.100:5000',
      'http://192.168.174.130:5000',
      'http://localhost:5000'
    ]
    
    // 从本地存储读取用户配置的地址
    const savedUrl = wx.getStorageSync('serverUrl')
    if (savedUrl) {
      this.globalData.baseUrl = savedUrl
      return
    }
    
    // 默认使用配置地址
    this.globalData.baseUrl = 'http://192.168.174.130:5000'
    
    // 可选：自动检测可用地址（需要后端支持检测接口）
    console.log('当前服务器地址:', this.globalData.baseUrl)
  },

  globalData: {
    userInfo: null,
    baseUrl: 'https://f4a03cd02ca6.ngrok-free.app', // 默认后端地址
    
    // 获取完整图片URL
    getImageUrl(url) {
      if (!url) return ''
      if (url.startsWith('http')) return url
      return this.baseUrl + url
    }
  }
})