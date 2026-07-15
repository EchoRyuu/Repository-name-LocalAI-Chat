# -*- coding: utf-8 -*-
"""本地网页前端的桥接服务。

浏览器不能直接使用 TCP Socket，因此本文件提供 HTTP 接口，并在服务器端
维持到 Socket_server.py 的连接。它只使用 Python 标准库，无需额外安装 Flask。
"""

import json
import os
import socket
import threading
import uuid
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

SOCKET_HOST = os.getenv("SOCKET_HOST", "127.0.0.1")
SOCKET_PORT = int(os.getenv("SOCKET_PORT", "9527"))
# 监听所有本机网卡，才允许同一局域网的其他设备访问网页。
# 浏览器访问时请使用本机局域网 IP，例如：http://192.168.1.10:8080
WEB_HOST = os.getenv("WEB_HOST", "0.0.0.0")
WEB_PORT = int(os.getenv("WEB_PORT", "8080"))
ROOT = Path(__file__).resolve().parent

# 每个浏览器会话持有一条已登录的 TCP 连接；锁防止两个请求同时读写同一连接。
sessions = {}
sessions_lock = threading.Lock()


def receive_text(connection):
    """读取 Socket_server 的一条回复（当前学习项目使用一次 send 对应一次回复）。"""
    data = connection.recv(8192)
    if not data:
        raise ConnectionError("Socket 服务已断开")
    return data.decode("utf-8")


class ChatHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.path = "/index.html"
            return super().do_GET()
        if self.path == "/api/health":
            return self.send_json({"ok": True, "socket_server": f"{SOCKET_HOST}:{SOCKET_PORT}"})
        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self):
        if self.path not in {"/api/login", "/api/register", "/api/chat", "/api/logout"}:
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
            if self.path == "/api/login":
                result, session_id = self.login(payload)
                self.send_json(result, session_id=session_id)
            elif self.path == "/api/register":
                result, session_id = self.register(payload)
                self.send_json(result, session_id=session_id)
            elif self.path == "/api/chat":
                self.send_json(self.chat(payload))
            else:
                self.send_json(self.logout())
        except (OSError, ValueError, json.JSONDecodeError, ConnectionError) as error:
            self.send_json({"ok": False, "message": str(error)}, status=HTTPStatus.BAD_REQUEST)

    def login(self, payload):
        user_id = str(payload.get("user_id", "")).strip()
        password = str(payload.get("password", "")).strip()
        if not user_id or not password:
            raise ValueError("请输入用户 ID 和密码")
        connection = socket.create_connection((SOCKET_HOST, SOCKET_PORT), timeout=8)
        receive_text(connection)  # “Please enter your user id”
        connection.sendall(user_id.encode("utf-8"))
        next_message = receive_text(connection)
        if "Invalid user id" in next_message:
            connection.close()
            raise ValueError("用户不存在，请使用“注册”")
        connection.sendall(password.encode("utf-8"))
        reply = receive_text(connection)
        if "already logged in" not in reply:
            connection.close()
            raise ValueError(reply)
        return {"ok": True, "message": reply}, self.save_session(connection)

    def register(self, payload):
        user_id = str(payload.get("user_id", "")).strip()
        password = str(payload.get("password", "")).strip()
        if not user_id or not password:
            raise ValueError("请输入用户 ID 和密码")
        connection = socket.create_connection((SOCKET_HOST, SOCKET_PORT), timeout=8)
        receive_text(connection)
        connection.sendall(user_id.encode("utf-8"))
        next_message = receive_text(connection)
        if "Invalid user id" not in next_message:
            connection.close()
            raise ValueError("用户已存在，请使用“登录”")
        connection.sendall(b"y")
        receive_text(connection)  # 密码规则提示
        connection.sendall(password.encode("utf-8"))
        reply = receive_text(connection)
        if "Register successfully" not in reply:
            connection.close()
            raise ValueError(reply)
        return {"ok": True, "message": reply}, self.save_session(connection)

    def chat(self, payload):
        message = str(payload.get("message", "")).strip()
        if not message:
            raise ValueError("消息不能为空")
        session = self.get_session()
        if session is None:
            raise ValueError("登录已过期，请重新登录")
        connection, lock = session
        with lock:
            connection.sendall(message.encode("utf-8"))
            return {"ok": True, "reply": receive_text(connection)}

    def logout(self):
        session_id = self.get_cookie("chat_session")
        if session_id:
            with sessions_lock:
                session = sessions.pop(session_id, None)
            if session:
                session[0].close()
        return {"ok": True}

    def save_session(self, connection):
        session_id = uuid.uuid4().hex
        with sessions_lock:
            sessions[session_id] = (connection, threading.Lock())
        return session_id

    def get_session(self):
        session_id = self.get_cookie("chat_session")
        with sessions_lock:
            return sessions.get(session_id)

    def get_cookie(self, name):
        cookie = SimpleCookie(self.headers.get("Cookie"))
        return cookie[name].value if name in cookie else None

    def send_json(self, data, status=HTTPStatus.OK, session_id=None):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if session_id:
            self.send_header("Set-Cookie", f"chat_session={session_id}; HttpOnly; SameSite=Lax; Path=/")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print("[Web]", format % args)


if __name__ == "__main__":
    # 让 SimpleHTTPRequestHandler 从本项目目录读取 index.html。
    import os
    os.chdir(ROOT)
    print(f"网页已启动：http://{WEB_HOST}:{WEB_PORT}")
    print(f"正在连接 Socket 服务：{SOCKET_HOST}:{SOCKET_PORT}")
    ThreadingHTTPServer((WEB_HOST, WEB_PORT), ChatHandler).serve_forever()
