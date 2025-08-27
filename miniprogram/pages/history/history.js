// 获取应用实例
const app = getApp()

Page({
  data: {
    historyList: []
  },

  onLoad() {
    this.loadHistory()
  },

  onShow() {
    this.loadHistory()
  },

  // 加载历史记录
  loadHistory() {
    try {
      const history = wx.getStorageSync('history') || []
      
      // 添加平台对应文字
      const platformMap = {
        'xiaohongshu': '小红书',
        'meituan': '美团',
        'dianping': '大众点评'
      }
      
      const historyList = history.map(item => ({
        ...item,
        platformText: platformMap[item.platform] || item.platform,
        date: this.formatDate(item.timestamp)
      }))
      
      this.setData({
        historyList: historyList.reverse() // 最新的在前面
      })
    } catch (error) {
      console.error('加载历史记录失败:', error)
    }
  },

  // 格式化日期
  formatDate(timestamp) {
    const date = new Date(timestamp)
    const now = new Date()
    const diff = now - date
    
    if (diff < 60000) {
      return '刚刚'
    } else if (diff < 3600000) {
      return Math.floor(diff / 60000) + '分钟前'
    } else if (diff < 86400000) {
      return Math.floor(diff / 3600000) + '小时前'
    } else {
      const month = date.getMonth() + 1
      const day = date.getDate()
      const hours = date.getHours().toString().padStart(2, '0')
      const minutes = date.getMinutes().toString().padStart(2, '0')
      return `${month}月${day}日 ${hours}:${minutes}`
    }
  },

  // 复制历史记录
  copyItem(e) {
    const index = e.currentTarget.dataset.index
    const item = this.data.historyList[index]
    
    const content = `标题：${item.title}\n\n正文：${item.content}`
    
    wx.setClipboardData({
      data: content,
      success: () => {
        wx.showToast({
          title: '已复制到剪贴板',
          icon: 'success'
        })
      }
    })
  },

  // 删除历史记录
  deleteItem(e) {
    const index = e.currentTarget.dataset.index
    const item = this.data.historyList[index]
    
    wx.showModal({
      title: '确认删除',
      content: '确定要删除这条历史记录吗？',
      success: (res) => {
        if (res.confirm) {
          try {
            let history = wx.getStorageSync('history') || []
            
            // 根据时间戳删除对应的记录
            history = history.filter(h => h.timestamp !== item.timestamp)
            
            wx.setStorageSync('history', history)
            this.loadHistory()
            
            wx.showToast({
              title: '删除成功',
              icon: 'success'
            })
          } catch (error) {
            wx.showToast({
              title: '删除失败',
              icon: 'error'
            })
          }
        }
      }
    })
  },

  // 清空历史记录
  clearHistory() {
    wx.showModal({
      title: '清空确认',
      content: '确定要清空所有历史记录吗？此操作不可恢复！',
      success: (res) => {
        if (res.confirm) {
          try {
            wx.removeStorageSync('history')
            this.setData({
              historyList: []
            })
            wx.showToast({
              title: '已清空',
              icon: 'success'
            })
          } catch (error) {
            wx.showToast({
              title: '操作失败',
              icon: 'error'
            })
          }
        }
      }
    })
  }
})