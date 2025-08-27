# ngrok 配置指南

## 快速设置

### 1. 注册ngrok账号
访问 https://dashboard.ngrok.com/signup 注册免费账号

### 2. 获取认证token
访问 https://dashboard.ngrok.com/get-started/your-authtoken 获取真实token

### 3. 启动ngrok
```bash
# 进入backend目录
cd /home/hadoop/workspace/wordaigen/restaurant-copywriter/backend

# 启动后端服务
python3 app.py &

# 配置ngrok（替换YOUR_TOKEN为真实token）
ngrok authtoken YOUR_TOKEN

# 启动ngrok映射
ngrok http 5000
```

### 4. 获取HTTPS地址
启动后，ngrok会显示类似：
```
Forwarding: https://abc123.ngrok.io -> http://localhost:5000
```

### 5. 更新小程序配置
使用获取到的HTTPS地址更新小程序：

#### 方法1：临时开发环境
在微信开发者工具中：
- 项目详情 → 本地设置 → 勾选"不校验合法域名"

#### 方法2：生产环境
1. 登录微信公众平台
2. 开发 → 开发设置 → 服务器域名
3. 添加request合法域名：`https://abc123.ngrok.io`

### 6. 更新小程序代码
将app.js中的baseUrl改为ngrok提供的地址：
```javascript
// restaurant-wxapp/miniprogram/app.js
globalData: {
  userInfo: null,
  baseUrl: 'https://abc123.ngrok.io' // 替换为实际ngrok地址
}
```

## 替代方案

### 使用其他内网穿透工具
- **localtunnel**: `npx localtunnel --port 5000`
- **serveo**: `ssh -R 80:localhost:5000 serveo.net`
- **frp**: 自建内网穿透

### 开发环境配置
在开发阶段，建议直接在微信开发者工具中：
1. 打开项目详情
2. 本地设置
3. 勾选"不校验合法域名、web-view（业务域名）、TLS版本以及HTTPS证书"