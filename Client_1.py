# -*- coding: utf-8 -*-

"""
@Author : 高橋歲
@Time   : 9/7/2026 11:20
@File   : Client_1.py
@IDE    : PyCharm
@Desc   :
"""

import socket

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("127.0.0.1", 9527))

recv = client.recv(1024).decode(encoding='utf-8')
print(recv)

while True:


    msg = input("请输入:")
    client.send(msg.encode('utf-8'))

    if msg == "exit":
        break

    data = client.recv(1024)
    print("服务器:", data.decode('utf-8'))
