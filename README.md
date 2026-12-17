# 星辰智能体 Token 获取工具

从浏览器中自动提取星辰智能体（agent.teleai.com.cn）的 operationToken，用于云电脑保活等场景。

## 功能

- 自动检测 Edge / Chrome 浏览器（Windows / macOS / Linux）
- 打开登录页 → 扫码登录 → 自动提取 operationToken
- Token 自动复制到剪贴板 + 保存到桌面文件
- 纯本地运行，不上传任何数据

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动工具

```bash
python get_token_tool.py
```

或直接双击 `启动Token工具.bat`（Windows）。

### 3. 使用

浏览器打开 http://127.0.0.1:9999

1. 点击「打开登录页」→ 浏览器弹出星辰智能体登录页
2. 扫码登录
3. 关闭浏览器窗口
4. 点击「获取 Token」→ 自动提取并复制到剪贴板

## 原理

通过 Chrome DevTools Protocol（CDP）远程调试接口读取浏览器 cookie 中的 operationToken，不需要手动 F12 抓包。

## 文件说明

| 文件 | 说明 |
|------|------|
| `get_token_tool.py` | 主程序 |
| `启动Token工具.bat` | Windows 一键启动脚本 |
| `requirements.txt` | Python 依赖 |

## 注意事项

- Token 约 29 天有效，过期后重新获取
- 仅供自己账号使用，请勿分享 token
- 需要本机已安装 Edge 或 Chrome 浏览器

> AI生成
