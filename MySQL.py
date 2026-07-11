# -*- coding: utf-8 -*-

"""
@Author : 高橋歲
@Time   : 6/7/2026 20:10
@File   : MySQL.py
@IDE    : PyCharm
@Desc   :
"""

import pymysql

class MySQL:
    def __init__(self, host, port, user, password, charset):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.charset = charset

    #创建与mysql数据库的连接
    def connect(self):
       connection = pymysql.connect(host=self.host,
                                    port=self.port,
                                    user=self.user,
                                    password=self.password,
                                    charset=self.charset)
       return connection

    def Exec_SQL(self):
        connection = self.connect()
        cursor = connection.cursor()

        while True:
            try:
                sql = input('请输入要执行的sql语句(exit退出执行):')
                if sql == 'exit':
                    break
                else:
                    cursor.execute(sql)
                    result = cursor.fetchall()
                    print(result)

                    connection.commit()
            except Exception as e:
                print(e)
                connection.rollback()
                continue

        cursor.close()
        connection.close()

if __name__ == '__main__':
    show_sql = MySQL(host='localhost',port=3306,user='root',password='root',charset='utf8')
    show_sql.connect()
    show_sql.Exec_SQL()






