# 餐厅文案生成器 - 微信小程序

## 配置说明

### 1. 域名配置（解决第一个问题）
在微信开发者工具中：
- 打开项目详情 → 本地设置
- 勾选 **"不校验合法域名、web-view（业务域名）、TLS版本以及HTTPS证书"**
- 或者在开发环境中使用内网穿透工具如 ngrok/frp

### 2. 图片资源（解决第二个问题）
由于实际图片文件需要下载，请按以下步骤操作：

#### 方法一：使用占位图片
在项目根目录执行：
```bash
cd miniprogram/images
# 下载图标文件（建议使用网络下载）
# 或者使用微信小程序提供的默认图标
```

#### 方法二：使用base64图片（推荐）
我已将图标转换为base64格式，可以在代码中直接使用：

**在app.json中修改图标路径为base64：**

```json
{
  "pagePath": "pages/index/index",
  "iconPath": "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEwIDIwVjE0SDEwVjIwWk0xNCAyMFYxNEgxNFYyMFpNNiAyMFYxMEg2VjIwWk0xOCAyMFYxMEgxOFYyMFoiIHN0cm9rZT0iIzY2N0VFQSIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz4KPC9zdmc+",
  "selectedIconPath": "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEwIDIwVjE0SDEwVjIwWk0xNCAyMFYxNEgxNFYyMFpNNiAyMFYxMEg2VjIwWk0xOCAyMFYxMEgxOFYyMFoiIHN0cm9rZT0iIzc2NEJBMiIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz4KPC9zdmc+"
}
```

### 3. 字体优化（已完成）
已在以下文件中优化了字体大小：
- `pages/index/index.wxss` - 减小标题、关键词标签、按钮字体
- `pages/history/history.wxss` - 减小历史记录页面字体

### 4. 快速开始

#### 开发环境
```bash
# 启动后端（在192.168.174.130上）
cd backend
python3 app.py

# 微信小程序直接使用微信开发者工具打开
```

#### 生产环境
1. 在192.168.174.130上启动后端服务
2. 微信小程序配置合法域名：
   - 登录[微信公众平台](https://mp.weixin.qq.com)
   - 开发 → 开发设置 → 服务器域名
   - 添加request合法域名：`http://192.168.174.130:5000`

## 功能特性
- ✅ 图片上传（拍照/相册选择）
- ✅ 关键词选择（8个随机关键词）
- ✅ 平台选择（小红书、美团、大众点评）
- ✅ AI文案生成
- ✅ 历史记录保存
- ✅ 一键复制功能
- ✅ 优雅UI设计