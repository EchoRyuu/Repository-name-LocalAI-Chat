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
    def __init__(self, host, port, user, password, charset, database):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.charset = charset
        self.database = database

    #创建与mysql数据库的连接
    def connect(self):
       connection = pymysql.connect(host=self.host,
                                    port=self.port,
                                    user=self.user,
                                    password=self.password,
                                    charset=self.charset,
                                    database=self.database)
       return connection

    def input_exec_sql(self):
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

    def query_user(self, user_id):
        connection = self.connect()
        cursor = connection.cursor()

        try:
            sql = 'select user_id from user_info where user_id = %s'

            cursor.execute(sql, (user_id,))
            result = cursor.fetchone()

        except Exception as e:
            print(e)
            connection.rollback()

        finally:
            cursor.close()
            connection.close()
            return result

    def query_password(self, user_id, input_password):
        connection = self.connect()
        cursor = connection.cursor()

        try:
            sql = 'select password from user_info where user_id = %s'

            cursor.execute(sql, (user_id,))
            result = cursor.fetchone()

            if input_password == result[0].strip():
                return True
            else:
                return False

        except Exception as e:
            print(e)
            connection.rollback()

        finally:
            cursor.close()
            connection.close()


    def insert_user(self, user_id, password):
        connection = self.connect()
        cursor = connection.cursor()

        try:
            sql = 'insert into user_info values(%s, %s)'
            cursor.execute(sql, (user_id, password))

            connection.commit()

            return True
        except Exception as e:
            print(e)
            connection.rollback()
            return False

        finally:
            cursor.close()
            connection.close()

    def insert_chat(self, user_id, role, message ):
        connection = self.connect()
        cursor = connection.cursor()

        try:
            sql = 'insert into chat_log (user_id, role, message) values(%s, %s, %s)'
            cursor.execute(sql, (user_id, role, message))
            connection.commit()
            return True
        except Exception as e:
            print(e)
            connection.rollback()
            return False
        finally:
            cursor.close()
            connection.close()

if __name__ == '__main__':
    show_sql = MySQL(host='localhost',port=3306,user='root',password='root',charset='utf8', database='test')
    show_sql.input_exec_sql()







