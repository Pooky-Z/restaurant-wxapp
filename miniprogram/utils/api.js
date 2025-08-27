// API工具函数
const baseUrl = 'http://localhost:5000';

// 通用请求封装
function request(options) {
  return new Promise((resolve, reject) => {
    wx.request({
      url: baseUrl + options.url,
      method: options.method || 'GET',
      data: options.data || {},
      header: {
        'Content-Type': 'application/json',
        ...options.header
      },
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data);
        } else {
          reject(res);
        }
      },
      fail: reject
    });
  });
}

// 上传图片
function uploadImage(filePath) {
  return new Promise((resolve, reject) => {
    wx.uploadFile({
      url: baseUrl + '/api/upload',
      filePath: filePath,
      name: 'image',
      success: (res) => {
        const data = JSON.parse(res.data);
        if (data.url) {
          resolve(baseUrl + data.url);
        } else {
          reject(data);
        }
      },
      fail: reject
    });
  });
}

// 生成文案
function generateContent(keywords, platform, imageUrl) {
  return request({
    url: '/api/generate',
    method: 'POST',
    data: {
      keywords,
      platform,
      image_url: imageUrl
    }
  });
}

module.exports = {
  request,
  uploadImage,
  generateContent
};