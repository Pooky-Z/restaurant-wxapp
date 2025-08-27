# ngrok内网穿透配置指南

## 1. ngrok简介
ngrok是一个反向代理服务，可以将本地服务器暴露到公网，便于微信小程序开发和测试。通过ngrok，您可以使用HTTPS域名访问本地开发环境。

## 2. ngrok安装指南

### 2.1 下载ngrok

#### Linux系统
```bash
# 下载ngrok（64位）
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz

# 解压
tar -xzf ngrok-v3-stable-linux-amd64.tgz

# 移动到系统路径
sudo mv ngrok /usr/local/bin/

# 验证安装
ngrok version
```

#### macOS系统
```bash
# 使用Homebrew安装
brew install ngrok

# 或者手动下载
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-darwin-amd64.zip
unzip ngrok-v3-stable-darwin-amd64.zip
sudo mv ngrok /usr/local/bin/
```

#### Windows系统
1. 下载Windows版：https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip
2. 解压到任意目录
3. 将ngrok.exe添加到系统PATH环境变量

### 2.2 注册和配置

#### 注册账号
1. 访问 https://dashboard.ngrok.com/signup 注册账号
2. 登录后获取你的authtoken：https://dashboard.ngrok.com/get-started/your-authtoken

#### 配置authtoken
```bash
# 配置认证token（替换为你的token）
ngrok config add-authtoken your_authtoken_here

# 验证配置
ngrok config check
```

## 3. 微信小程序开发环境配置

### 3.1 基本使用

#### 启动HTTP隧道（端口5000示例）
```bash
# 启动本地5000端口的HTTP隧道
ngrok http 5000

# 启动后输出示例：
# Session Status                online
# Account                       your@email.com (Plan: Free)
# Version                       3.x.x
# Region                        United States (us)
# Web Interface                 http://127.0.0.1:4040
# Forwarding                    https://abc123.ngrok.io -> http://localhost:5000
```

#### 自定义子域名（付费功能）
```bash
# 使用自定义子域名（需要付费计划）
ngrok http --subdomain=myrestaurant 5000
# 访问地址: https://myrestaurant.ngrok.io
```

### 3.2 微信小程序配置

#### 配置合法域名
1. 登录[微信小程序管理后台](https://mp.weixin.qq.com/)
2. 进入「开发」→「开发设置」
3. 在「服务器域名」中添加ngrok域名：
   - request合法域名：`https://abc123.ngrok.io`
   - uploadFile合法域名：`https://abc123.ngrok.io`
   - downloadFile合法域名：`https://abc123.ngrok.io`

#### 项目中配置
在小程序的`app.js`或`utils/api.js`中修改API地址：
```javascript
// 开发环境使用ngrok域名
const API_BASE_URL = 'https://abc123.ngrok.io';

// 生产环境使用正式域名
// const API_BASE_URL = 'https://your-production-domain.com';
```

## 4. 高级配置

### 4.1 配置文件
创建`~/.ngrok2/ngrok.yml`配置文件：

```yaml
version: "2"
authtoken: your_authtoken_here
region: ap

# 定义隧道配置
tunnels:
  restaurant-wxapp:
    addr: 5000
    proto: http
    subdomain: restaurant-wxapp-dev
    
  restaurant-wxapp-https:
    addr: 5000
    proto: https
    subdomain: restaurant-wxapp-https
    
  restaurant-wxapp-tcp:
    addr: 22
    proto: tcp
```

### 4.2 启动指定隧道
```bash
# 启动配置文件中的隧道
ngrok start restaurant-wxapp

# 启动多个隧道
ngrok start restaurant-wxapp restaurant-wxapp-https

# 启动所有隧道
ngrok start --all
```

### 4.3 后台运行
```bash
# 后台运行ngrok
nohup ngrok http 5000 --log=stdout > ngrok.log 2>&1 &

# 查看进程
ps aux | grep ngrok

# 停止ngrok
pkill ngrok
```

## 5. 实用脚本

### 5.1 启动脚本（start-ngrok.sh）
```bash
#!/bin/bash
# start-ngrok.sh - 启动ngrok隧道

# 设置颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}启动ngrok隧道...${NC}"

# 检查端口是否被占用
if lsof -i :5000 > /dev/null 2>&1; then
    echo -e "${GREEN}端口5000已被占用，继续启动ngrok...${NC}"
else
    echo -e "${YELLOW}警告: 端口5000未被占用，请确保后端服务已启动${NC}"
fi

# 启动ngrok
ngrok http 5000 --log-level=info > ngrok.log 2>&1 &
NGROK_PID=$!
echo $NGROK_PID > ngrok.pid

echo -e "${GREEN}ngrok已启动，PID: $NGROK_PID${NC}"
echo -e "${GREEN}查看实时日志: tail -f ngrok.log${NC}"
echo -e "${GREEN}Web控制台: http://localhost:4040${NC}"

# 等待2秒后获取URL
sleep 2
echo -e "${GREEN}正在获取公网URL...${NC}"
sleep 3

# 获取ngrok URL
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url' 2>/dev/null)
if [ "$NGROK_URL" != "null" ] && [ -n "$NGROK_URL" ]; then
    echo -e "${GREEN}公网URL: ${NGROK_URL}${NC}"
    echo -e "${GREEN}请将以下域名添加到微信小程序后台:${NC}"
    echo -e "${YELLOW}$NGROK_URL${NC}"
else
    echo -e "${RED}获取URL失败，请检查ngrok.log${NC}"
fi
```

### 5.2 停止脚本（stop-ngrok.sh）
```bash
#!/bin/bash
# stop-ngrok.sh - 停止ngrok隧道

if [ -f "ngrok.pid" ]; then
    NGROK_PID=$(cat ngrok.pid)
    if ps -p $NGROK_PID > /dev/null 2>&1; then
        kill $NGROK_PID
        echo "ngrok已停止 (PID: $NGROK_PID)"
        rm ngrok.pid
    else
        echo "ngrok进程不存在"
        rm ngrok.pid
    fi
else
    echo "未找到ngrok.pid文件"
    # 尝试通过进程名查找
    NGROK_PIDS=$(pgrep -f "ngrok")
    if [ -n "$NGROK_PIDS" ]; then
        echo "找到ngrok进程: $NGROK_PIDS"
        kill $NGROK_PIDS
        echo "已停止所有ngrok进程"
    else
        echo "未找到ngrok进程"
    fi
fi
```

### 5.3 状态检查脚本（check-ngrok.sh）
```bash
#!/bin/bash
# check-ngrok.sh - 检查ngrok状态

if [ -f "ngrok.pid" ]; then
    NGROK_PID=$(cat ngrok.pid)
    if ps -p $NGROK_PID > /dev/null 2>&1; then
        echo "ngrok正在运行 (PID: $NGROK_PID)"
        
        # 获取ngrok URL
        NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url' 2>/dev/null)
        if [ "$NGROK_URL" != "null" ] && [ -n "$NGROK_URL" ]; then
            echo "公网URL: $NGROK_URL"
        else
            echo "无法获取公网URL"
        fi
        
        # 显示Web控制台地址
        echo "Web控制台: http://localhost:4040"
    else
        echo "ngrok未运行 (PID文件存在但进程不存在)"
    fi
else
    echo "ngrok未运行"
fi

# 显示日志最后10行
if [ -f "ngrok.log" ]; then
    echo -e "\n最后10行日志:"
    tail -10 ngrok.log
fi
```

### 5.4 赋予执行权限
```bash
chmod +x start-ngrok.sh stop-ngrok.sh check-ngrok.sh
```

## 6. 微信小程序开发最佳实践

### 6.1 开发环境管理
```javascript
// utils/config.js
const config = {
    development: {
        apiBaseUrl: 'https://your-ngrok-url.ngrok.io',
        debug: true
    },
    production: {
        apiBaseUrl: 'https://your-production-domain.com',
        debug: false
    }
};

// 根据环境选择配置
const env = 'development'; // 开发环境
// const env = 'production'; // 生产环境

module.exports = {
    ...config[env]
};
```

### 6.2 请求封装
```javascript
// utils/request.js
const config = require('./config.js');

function request(options) {
    return new Promise((resolve, reject) => {
        wx.request({
            url: config.apiBaseUrl + options.url,
            method: options.method || 'GET',
            data: options.data || {},
            header: {
                'Content-Type': 'application/json',
                ...options.header
            },
            success: resolve,
            fail: reject
        });
    });
}

module.exports = request;
```

## 7. 故障排除

### 7.1 常见问题

#### 域名不合法
**错误信息**: `request:fail url not in domain list`
**解决方法**:
1. 登录微信小程序管理后台
2. 进入「开发」→「开发设置」
3. 在「服务器域名」中添加ngrok域名
4. 重新编译小程序

#### 证书错误
**错误信息**: `request:fail ssl hand shake error`
**解决方法**:
- ngrok使用有效证书，通常不会出现此问题
- 检查是否使用了正确的https域名

#### 连接超时
**错误信息**: `request:fail timeout`
**解决方法**:
1. 检查本地服务是否正常运行
2. 检查网络连接
3. 增加请求超时时间
4. 检查防火墙设置

### 7.2 调试技巧

#### 查看ngrok日志
```bash
# 实时查看日志
tail -f ngrok.log

# 查看Web控制台
open http://localhost:4040
```

#### 测试ngrok连接
```bash
# 测试ngrok URL是否可达
curl https://your-ngrok-url.ngrok.io/api/health

# 或者使用浏览器访问
# https://your-ngrok-url.ngrok.io
```

### 7.3 性能优化

1. **选择就近区域**: 使用`--region=ap`选择亚太地区
2. **减少请求大小**: 压缩图片和数据
3. **使用CDN**: 静态资源使用CDN加速
4. **缓存策略**: 合理使用本地缓存

## 8. 安全建议

1. **不要在生产环境使用ngrok**: 仅用于开发和测试
2. **限制访问**: 使用密码保护或IP白名单
3. **定期更换域名**: 避免长期使用固定域名
4. **监控流量**: 注意API调用次数和数据传输量
5. **及时关闭**: 开发完成后及时停止ngrok服务

## 9. 注意事项

1. **免费版限制**: 免费版ngrok每24小时会更换域名
2. **连接速度**: 免费版可能有速度限制
3. **并发连接**: 免费版有并发连接数限制
4. **域名变化**: 每次重启ngrok都可能获得新的域名
5. **微信小程序限制**: 域名变更需要重新配置小程序后台