#!/bin/bash

echo "🚀 启动微信小程序项目..."

# 检查Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ 请先安装 Python3"
    exit 1
fi

# 启动后端服务
echo "🌐 启动后端服务..."
cd backend
python3 -c "import flask" 2>/dev/null || python3 -m pip install flask --user -i https://pypi.tuna.tsinghua.edu.cn/simple
python3 app.py &
BACKEND_PID=$!

cd ..

echo "✅ 后端启动完成！"
echo "🎯 后端API地址: http://localhost:5000"
echo ""
echo "📱 接下来步骤："
echo "1. 打开微信开发者工具"
echo "2. 选择项目目录: $(pwd)/miniprogram"
echo "3. 点击“编译”运行小程序"
echo "4. 确保手机与电脑在同一网络下"
echo ""
echo "💡 如需真机调试："
echo "   将backend/baseUrl改为电脑IP地址"
echo "   如: http://192.168.1.100:5000"
echo ""
echo "按 Ctrl+C 停止后端服务"

# 等待用户输入
trap "kill $BACKEND_PID 2>/dev/null; exit" INT
wait