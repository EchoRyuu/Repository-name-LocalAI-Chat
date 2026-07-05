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
    def __inti__(self, server_socket):
        self.server_socket = server_socket

    def initialize_server(self):
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # 使用socket创建一个网络通信对象(基于IPV4)
        server_socket.bind(('0.0.0.0', 9527))  # 将所创建的通信对象server_socket,绑定本机的ip并且手动分配端口号
        server_socket.listen(128)  # 设置服务器同一时间可以接受多少客户端请求

    def handle_client(self,server_socket):
        while True:
            # 客户端请求建立后,服务器产生一个新的通信对象专门和已经客户端进行通信--connection(类似于电话专线),同时接收到client的address(IP和端口这类信息)
            connection, client_address = server_socket.accept()




    def msg_process(self, connection, client_address):
        while True:

            # 服务器收到client 发送来的字节型的消息数据
            bytes_contents = connection.recv(1024)
            str_contents = bytes_contents.decode(encoding='utf-8')

            if str_contents == 'exit':
                break

            else:
                # 把接收到的bytes_contents转换为大模型可以理解的数据结构
                # 发送给本地大模型
                # 接收本地大模型发回的数据
                # 转换数据为bytes或者str


                #将消息发送给client,这里目前还未接入本地模型,先用手动设置返回消息代替
                connection.send('这里是本地模型返回的信息'.encode(encoding='UTF-8'))



