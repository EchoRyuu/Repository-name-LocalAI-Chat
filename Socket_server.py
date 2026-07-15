# -*- coding: utf-8 -*-

"""
@Author : 高橋歲
@Time   : 5/7/2026 10:32
@File   : Socket_server.py
@IDE    : PyCharm
@Desc   :socket服务端  能够并发处理多个客户端请求
"""

from MySQL import MySQL

import os
import socket
import ollama
import threading
import re
from dotenv import load_dotenv


# 从项目根目录的 .env 读取本机配置；.env 不会提交到 GitHub。
load_dotenv()


class Server:
    def __init__(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # 使用socket创建一个网络通信对象(基于IPV4)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((os.getenv('SOCKET_BIND_HOST', '0.0.0.0'), int(os.getenv('SOCKET_PORT', '9527'))))
        self.server_socket.listen(128)  # 设置服务器同一时间可以接受多少客户端请求

        self.mysql = MySQL(
                host=os.getenv('MYSQL_HOST', '127.0.0.1'),
                port=int(os.getenv('MYSQL_PORT', '3306')),
                user=os.getenv('MYSQL_USER', 'root'),
                password=os.getenv('MYSQL_PASSWORD', ''),
                charset=os.getenv('MYSQL_CHARSET', 'utf8mb4'),
                database=os.getenv('MYSQL_DATABASE', 'localai_chat')
            )

    def start(self):

        print(f'Server started... waiting for client')

        while True:
            # 客户端请求建立后,服务器产生一个新的通信对象专门和已经客户端进行通信--connection(类似于电话专线),同时接收到client的address(IP和端口这类信息)
            connection, client_address = self.server_socket.accept()
            print(f'New client is attempting to connect. IP address:{client_address}')

           # ⭐ 每个客户端一个线程
            thread = threading.Thread(
                                      target=self.handle_client,
                                      args=(client_address, connection)
                                      )
            thread.start()

    def handle_client(self, client_address, connection):

        user_info = {}

        connection.send('Please enter your user id: '.encode(encoding='utf-8'))

        user_id = connection.recv(1024).decode(encoding='utf-8')

        #这里应该接入数据库来判断user_id是否存在
        query_result = self.mysql.query_user(user_id)
        if query_result == None:

            #使用一个循环让用户必须输入正确的 y 或 n
            while True:
                connection.send('Invalid user id, do you want to register a new one? (y/n): '.encode(encoding='utf-8'))
                answer = connection.recv(1024).decode(encoding='utf-8').lower().strip()
                if answer == 'y':
                    while True:
                        connection.send('密码长度6~12,只能包含数字字母下划线\nPlease enter your password: '.encode(encoding='utf-8'))
                        password = connection.recv(1024).decode(encoding='utf-8')
                        check_res = self.check_password(password)

                        if check_res == True:
                            # 把注册好的 user_id和password 写入数据库中
                            reg_result = self.mysql.insert_user(user_id, password)
                            print(f'用户注册信息已经成功写入数据库:{user_id}:{password}')

                            if reg_result == True:
                                connection.send(
                                    f'Register successfully!\n New user id: {user_id}. You are now logged in.\n既不快,也不准,你随便问,我瞎鸡儿答'.encode(
                                        encoding='utf8'))  # 注册成功直接视为登录成功，退出函数

                                # 修复：注册成功后立即进入聊天循环，并结束当前登录处理。
                                # 原来的 break 只会退出“密码输入”循环，外层循环仍会继续等待 y/n。
                                self.Chat_AI(user_id, client_address, connection)
                                return True
                            else:
                                connection.send('Register failed!'.encode(encoding='utf8'))

                            return False

                elif answer == 'n':
                    connection.send('Sorry, our AI is only available to registered users.'.encode(encoding='utf8'))
                    return False  # 拒绝注册，登录失败，退出函数
                else:
                    connection.send('Please enter y or n'.encode(encoding='utf8'))
        else:
            # 已有账号，验证密码
            max_chance = 3
            for i in range(1, max_chance + 1):
                connection.send('Please enter your password: '.encode(encoding='utf-8'))
                input_password = connection.recv(1024).decode(encoding='utf-8').strip()


                #此处的验证也需要接入数据库验证:
                password_result = self.mysql.query_password(user_id, input_password)
                if password_result == True:

                    connection.send('You are already logged in!'.encode(encoding='utf-8'))

                    # 登陆成功,接入聊天模型
                    self.Chat_AI(user_id, client_address, connection)

                    return True
                else:
                    chance_left = max_chance - i
                    if chance_left > 0:
                        connection.send(f'The password is incorrect, please enter again. Only {chance_left} chances are left.'.encode(encoding='utf-8'))
                    else:
                        connection.send('Sorry, login failed. Maximum attempts reached.'.encode(encoding='utf-8'))
                        return False


    def Chat_AI(self, user_id, client_address, connection):
            while True:
                # 服务器收到client 发送来的字节型的消息数据
                bytes_contents = connection.recv(1024)

                if not bytes_contents:
                    break

                str_contents = bytes_contents.decode(encoding='utf-8')
                #将用户发来的消息写入数据库:
                self.mysql.insert_chat(user_id,"用户", str_contents)

                print(f'成功写入:user_ip: {client_address}, message: {str_contents}')

                if str_contents.lower() == 'exit':
                    print('Client Disconnected')
                    break

                reply = self.AI_reply(str_contents)
                connection.send(reply.encode(encoding='utf-8'))

                # 将AI回复用户的消息写入数据库
                self.mysql.insert_chat(user_id, 'Assistant', reply)
                print('AI回复已经成功写入!')

            connection.close()
            print(f'Client {client_address} disconnected')

    def AI_reply(self, str_contents):

        ollama_client = ollama.Client(host=os.getenv('OLLAMA_HOST', 'http://127.0.0.1:11434'))

        model_respond = ollama_client.chat(
            model=os.getenv('OLLAMA_MODEL', 'qwen2.5:7b'),
            messages=[{'role':'user', 'content':str_contents}]
        )
        str_model_respond = model_respond.message.content

        return str_model_respond

    def check_password(self, password):
        if 6 <= len(password) <= 12:
            if re.findall(r'^[A-Za-z0-9_]{6,12}$', password):
                return True
        return False


if __name__ == '__main__':
    server = Server()

    server.start()

