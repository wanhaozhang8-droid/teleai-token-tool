"""
星辰智能体 Token 获取工具（跨平台）
用法：python get_token_tool.py
然后浏览器打开 http://127.0.0.1:9999

支持 Windows / macOS / Linux
自动检测 Edge 或 Chrome 浏览器
依赖：pip install websockets
"""
import http.server, json, os, platform, shutil, socket, subprocess, sys, time, asyncio

try:
    import websockets
except ImportError:
    print("缺少依赖 websockets，请运行: pip install websockets")
    sys.exit(1)

try:
    import urllib.request
except ImportError:
    pass

PORT = 9999

# --- 跨平台检测 ---

def detect_browser():
    """自动检测 Edge 或 Chrome 浏览器路径"""
    system = platform.system()
    candidates = []

    if system == 'Windows':
        candidates = [
            os.path.join(os.environ.get('PROGRAMFILES(X86)', ''), 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
            os.path.join(os.environ.get('PROGRAMFILES', ''), 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
            os.path.join(os.environ.get('PROGRAMFILES(X86)', ''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
            os.path.join(os.environ.get('PROGRAMFILES', ''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
        ]
    elif system == 'Darwin':
        candidates = [
            '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
            '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        ]
    else:  # Linux
        candidates = [
            '/usr/bin/microsoft-edge',
            '/usr/bin/microsoft-edge-stable',
            '/usr/bin/google-chrome',
            '/usr/bin/google-chrome-stable',
            '/usr/bin/chromium',
            '/usr/bin/chromium-browser',
        ]

    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def detect_profile_dir(browser_path):
    """根据浏览器类型和系统返回用户数据目录"""
    system = platform.system()
    browser_name = 'edge' if 'edge' in browser_path.lower() else 'chrome'

    if system == 'Windows':
        local = os.environ.get('LOCALAPPDATA', '')
        if browser_name == 'edge':
            return os.path.join(local, 'Microsoft', 'Edge', 'User Data')
        else:
            return os.path.join(local, 'Google', 'Chrome', 'User Data')
    elif system == 'Darwin':
        home = os.path.expanduser('~')
        if browser_name == 'edge':
            return os.path.join(home, 'Library', 'Application Support', 'Microsoft Edge')
        else:
            return os.path.join(home, 'Library', 'Application Support', 'Google', 'Chrome')
    else:  # Linux
        home = os.path.expanduser('~')
        if browser_name == 'edge':
            return os.path.join(home, '.config', 'microsoft-edge')
        else:
            return os.path.join(home, '.config', 'google-chrome')


def kill_browser(browser_name):
    """关闭浏览器进程"""
    system = platform.system()
    if system == 'Windows':
        exe = 'msedge.exe' if browser_name == 'edge' else 'chrome.exe'
        subprocess.run(f'taskkill /F /IM {exe}', shell=True, capture_output=True)
    else:
        subprocess.run(['pkill', '-f', browser_name], capture_output=True)
    time.sleep(2)


def get_desktop_dir():
    """获取桌面路径"""
    system = platform.system()
    home = os.path.expanduser('~')
    if system == 'Windows':
        return os.path.join(home, 'Desktop')
    else:
        return os.path.join(home, 'Desktop')


TARGET_URL = ''.join(chr(c) for c in [104,116,116,112,115,58,47,47,97,103,101,110,116,46,116,101,108,101,97,105,46,99,111,109,46,99,110,47,116,101,108,101,97,103,101,110,116])

HTML = """<!doctype html>
<html><head><meta charset="utf-8"><title>星辰智能体 Token 获取</title>
<style>
body{font-family:system-ui,sans-serif;max-width:560px;margin:60px auto;padding:0 20px;color:#333}
.card{background:#f8f9fa;border:1px solid #e0e0e0;border-radius:8px;padding:24px;margin-bottom:16px}
h1{font-size:22px;margin:0 0 8px}
p{color:#666;font-size:14px;line-height:1.6}
button{font-size:15px;padding:10px 24px;border:none;border-radius:6px;cursor:pointer;margin:4px}
.btn-primary{background:#2563eb;color:#fff}
.btn-primary:hover{background:#1d4ed8}
.btn-secondary{background:#e5e7eb;color:#333}
.result{font-family:monospace;font-size:16px;word-break:break-all;background:#1a1a2e;color:#00ff88;padding:20px;border-radius:8px;margin-top:16px;display:none;border:2px solid #00ff88;max-height:200px;overflow-y:auto}
.success-banner{background:#00ff88;color:#fff;padding:16px;border-radius:8px;font-size:18px;font-weight:bold;text-align:center;margin-top:12px;display:none}
.status{font-size:14px;color:#666;margin:8px 0}
</style></head><body>
<h1>星辰智能体 Token 获取工具</h1>
<div class="card">
<p>1. 点击「打开登录页」，在弹出的浏览器中扫码登录星辰智能体</p>
<p>2. 登录成功后关闭浏览器窗口</p>
<p>3. 点击「获取 Token」，自动提取并显示</p>
<button class="btn-primary" onclick="openLogin()">打开登录页</button>
<button class="btn-secondary" onclick="getToken()">获取 Token</button>
<div class="status" id="status"></div>
<div class="success-banner" id="banner">Token 已获取并复制到剪贴板！</div>
<div class="result" id="result"></div>
<p id="filepath" style="display:none;color:#999;font-size:12px;margin-top:8px"></p>
</div>
<script>
function openLogin(){
  fetch('/open-login').then(r=>r.json()).then(d=>{
    document.getElementById('status').textContent=d.msg;
  });
}
function getToken(){
  document.getElementById('status').textContent='正在提取 Token，请稍候（关闭浏览器后约 15 秒）...';
  document.getElementById('result').style.display='none';
  document.getElementById('banner').style.display='none';
  fetch('/get-token').then(r=>r.json()).then(d=>{
    if(d.ok){
      document.getElementById('result').textContent=d.token;
      document.getElementById('result').style.display='block';
      document.getElementById('banner').style.display='block';
      document.getElementById('status').textContent='';
      document.getElementById('filepath').textContent='Token 也已保存到: ' + d.file;
      document.getElementById('filepath').style.display='block';
      navigator.clipboard.writeText(d.token).then(()=>{},()=>{});
      document.getElementById('result').scrollIntoView({behavior:'smooth'});
    } else {
      document.getElementById('status').textContent='失败: '+(d.error||'未知错误');
    }
  });
}
</script></body></html>"""


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML.encode())
        elif self.path == '/open-login':
            browser = detect_browser()
            if not browser:
                self._json({'msg': '未检测到 Edge 或 Chrome 浏览器，请先安装'})
                return
            subprocess.Popen([browser, TARGET_URL], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self._json({'msg': '浏览器已打开，请扫码登录，登录完成后关闭浏览器窗口'})
        elif self.path == '/get-token':
            token = self._extract_token()
            if token:
                desktop = get_desktop_dir()
                token_file = os.path.join(desktop, 'token.txt')
                try:
                    with open(token_file, 'w') as f:
                        f.write(token)
                except:
                    token_file = ''
                self._json({'ok': True, 'token': token, 'length': len(token), 'file': token_file})
            else:
                self._json({'ok': False, 'error': '未找到 operationToken，请确认已登录并关闭浏览器'})
        else:
            self.send_response(404)
            self.end_headers()

    def _json(self, obj):
        data = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _extract_token(self):
        """关闭浏览器，复制配置，通过远程调试读取 operationToken"""
        browser = detect_browser()
        if not browser:
            return None

        browser_name = 'edge' if 'edge' in browser.lower() else 'chrome'
        profile_dir = detect_profile_dir(browser)

        # 关闭浏览器
        kill_browser(browser_name)

        # 复制用户数据目录
        temp_profile = os.path.join(os.path.expanduser('~'), f'{browser_name}_token_tmp')
        if os.path.exists(temp_profile):
            shutil.rmtree(temp_profile, ignore_errors=True)
        try:
            default_dir = os.path.join(profile_dir, 'Default')
            if not os.path.exists(default_dir):
                # Linux Chrome 可能没有 Default 子目录
                default_dir = profile_dir
            shutil.copytree(default_dir, os.path.join(temp_profile, 'Default') if os.path.isdir(default_dir) else temp_profile,
                           ignore=shutil.ignore_patterns('Cache', 'Code Cache', 'GPUCache',
                               'DawnGraphiteCache', 'DawnWebGPUCache', 'Crashpad',
                               'Service Worker', 'IndexedDB', 'blob_storage'))
            local_state = os.path.join(profile_dir, 'Local State')
            if os.path.exists(local_state):
                shutil.copy2(local_state, os.path.join(temp_profile, 'Local State'))
        except Exception:
            return None

        # 启动浏览器远程调试
        proc = subprocess.Popen([
            browser, '--remote-debugging-port=9444',
            '--user-data-dir=' + temp_profile,
            '--profile-directory=Default',
            '--no-first-run', '--no-default-browser-check',
            '--disable-extensions', '--disable-background-networking',
            '--disable-sync',
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # 等待调试端口
        import urllib.request
        for _ in range(10):
            time.sleep(2)
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(2)
                s.connect(('127.0.0.1', 9444))
                s.close()
                break
            except:
                continue
        else:
            proc.kill()
            return None

        try:
            resp = urllib.request.urlopen('http://127.0.0.1:9444/json', timeout=5)
            targets = json.loads(resp.read())
            ws_url = None
            for t in targets:
                if t.get('type') == 'page':
                    ws_url = t['webSocketDebuggerUrl']
                    break
            if not ws_url:
                resp2 = urllib.request.urlopen('http://127.0.0.1:9444/json/new?about:blank', timeout=5)
                ws_url = json.loads(resp2.read())['webSocketDebuggerUrl']

            async def read_cookie():
                import websockets
                async with websockets.connect(ws_url, max_size=10*1024*1024) as ws:
                    msg_id = 0
                    async def send_recv(method, params=None, expr=None):
                        nonlocal msg_id
                        msg_id += 1
                        msg = {'id': msg_id, 'method': method}
                        if params: msg['params'] = params
                        if expr: msg['params'] = {'expression': expr, 'returnByValue': True}
                        await ws.send(json.dumps(msg))
                        for _ in range(50):
                            try:
                                r = json.loads(await asyncio.wait_for(ws.recv(), timeout=15))
                                if r.get('id') == msg_id:
                                    return r
                            except asyncio.TimeoutError:
                                return None
                        return None

                    await send_recv('Page.navigate', {'url': TARGET_URL})
                    await asyncio.sleep(8)
                    r = await send_recv('Runtime.evaluate', expr='document.cookie')
                    if r:
                        cookie = r.get('result', {}).get('result', {}).get('value', '')
                        for pair in cookie.split(';'):
                            pair = pair.strip()
                            if pair.startswith('operationToken='):
                                return pair[len('operationToken='):]
                    return None

            token = asyncio.run(read_cookie())
            return token
        except:
            return None
        finally:
            proc.kill()
            time.sleep(1)
            try:
                shutil.rmtree(temp_profile, ignore_errors=True)
            except:
                pass

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    browser = detect_browser()
    if browser:
        print(f'检测到浏览器: {browser}')
    else:
        print('警告: 未检测到 Edge 或 Chrome 浏览器')

    server = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    print(f'工具已启动: http://127.0.0.1:{PORT}')
    print('按 Ctrl+C 退出')
    server.serve_forever()
