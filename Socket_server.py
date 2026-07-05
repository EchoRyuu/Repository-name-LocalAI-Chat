# -*- coding: utf-8 -*-

"""
@Author : 高橋歲
@Time   : 5/7/2026 10:32
@File   : Socket_server.py
@IDE    : PyCharm
@Desc   :socket服务端  能够并发处理多个客户端请求
"""

import socket
import ollama


class Server:
    def __init__(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # 使用socket创建一个网络通信对象(基于IPV4)
        self.connection = None
        self.client_address = None

    def start(self):
        self.server_socket.bind(('0.0.0.0', 9527))  # 将所创建的通信对象server_socket,绑定本机的ip并且手动分配端口号
        self.server_socket.listen(128)  # 设置服务器同一时间可以接受多少客户端请求

        print(f'Server started... waiting for client')

        while True:
            # 客户端请求建立后,服务器产生一个新的通信对象专门和已经客户端进行通信--connection(类似于电话专线),同时接收到client的address(IP和端口这类信息)
            self.connection, self.client_address = self.server_socket.accept()
            print(f'New client is attempting to connect. IP address:{self.client_address}')

            self.handle_client()

    def handle_client(self):
        while True:
            # 服务器收到client 发送来的字节型的消息数据
            bytes_contents = self.connection.recv(1024)

            if not bytes_contents:
                break

            str_contents = bytes_contents.decode(encoding='utf-8')
            print(f'user_ip: {self.client_address}, message: {str_contents}')

            if str_contents.lower() == 'exit':
                print('Client Disconnected')
                break

            reply = self.process_message(str_contents)
            self.send_message(reply)



    def process_message(self, str_contents):

        ollama_client = ollama.Client(host='http://127.0.0.1:11434')

        model_respond = ollama_client.chat(model="qwen2.5:7b", messages=[{'role':'user', 'content':str_contents}])
        str_model_respond = model_respond.message.content
        return str_model_respond


    def send_message(self, str_model_respond):
        self.connection.send(str_model_respond.encode(encoding='utf-8'))


    def close_server(self):
        self.server_socket.close()

if __name__ == '__main__':
    server = Server()

    server.start()


