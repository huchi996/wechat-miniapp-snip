# WeChat Mini-Program Snip

微信小程序抓包工具 — 基于 mitmproxy + Flask，Windows 上一键抓取微信小程序的 HTTP/HTTPS 请求。

## 功能

- 一键启动/停止 mitmproxy 透明代理抓包
- Web UI 实时浏览捕获的请求列表，查看请求/响应详情
- 按域名、请求方法、关键字过滤
- 自动过滤无关流量（Microsoft、Google、Apple 等系统域名）
- 导出 JSON
- 中英双语切换

## 依赖

- Python 3.8+
- [mitmproxy](https://mitmproxy.org/)（命令行可用 `mitmdump`）
- Flask

```bash
pip install flask mitmproxy
```

## 使用

### 1. 以管理员身份运行

```bash
python app.py
```

浏览器打开 `http://localhost:5010`。

### 2. 安装证书

首次使用，点击页面上的 **Install Cert** 按钮，将 mitmproxy CA 证书安装到系统信任根证书。

### 3. 开始抓包

点击 **Start Capture**，工具会：

- 启动 `mitmdump` 代理（端口 8080）
- 设置 Windows 系统代理指向 `127.0.0.1:8080`
- 拦截并记录所有 HTTPS 流量

然后在微信 PC 客户端中打开小程序，所有 API 请求会实时出现在页面列表中。

### 4. 停止抓包

点击 **Stop**，工具会终止 `mitmdump` 进程并还原系统代理设置。

## 项目结构

```
├── app.py          # 入口，启动 Flask 服务器（端口 5010）
├── views.py        # Flask 路由，API 接口，抓包生命周期管理
├── capture.py      # mitmproxy addon，拦截响应并写入 JSON
├── store.py        # 数据层，读写/过滤/分页已捕获的条目
├── proxy.py        # Windows 代理设置、证书安装
├── templates/
│   └── index.html  # 单页面 HTML
├── static/
│   ├── js/
│   │   ├── app.js  # 前端主逻辑
│   │   └── i18n.js # 中英文翻译
│   └── css/
│       └── style.css
└── data/           # 运行时生成的抓包数据（自动创建）
    ├── captured_api.json
    └── .capture_state.json
```

## 注意事项

- 仅支持 Windows（代理设置通过注册表，证书通过 certutil）
- 需要管理员权限才能安装证书和设置系统代理
- 部分微信小程序可能使用证书固定（Certificate Pinning），导致无法解密 HTTPS 内容

## License

MIT
