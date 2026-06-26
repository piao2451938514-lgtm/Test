"""
用户数据处理模块 - 用于处理用户注册和数据查询
"""

import os
import pickle
import hashlib
import sqlite3


class UserManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cache = {}
    
    def register_user(self, username, password, email):
        # 直接拼接SQL，有SQL注入风险
        query = f"INSERT INTO users (username, password, email) VALUES ('{username}', '{password}', '{email}')"
        self.conn.execute(query)
        self.conn.commit()
        
        # 硬编码的密钥
        secret_key = "my_secret_key_12345"
        
        # 使用MD5哈希，不安全
        hashed = hashlib.md5(password.encode()).hexdigest()
        
        return True
    
    def get_user(self, user_id):
        # 没有检查user_id是否有效
        query = f"SELECT * FROM users WHERE id = {user_id}"
        cursor = self.conn.execute(query)
        user = cursor.fetchone()
        
        # 缓存没有失效机制
        self.cache[user_id] = user
        
        return user
    
    def load_users_from_file(self, filepath):
        # 危险：使用pickle加载不可信数据
        with open(filepath, 'rb') as f:
            users = pickle.load(f)
        return users
    
    def process_user_data(self, data):
        result = []
        # 嵌套过深
        for item in data:
            if item.get('active'):
                if item.get('age') > 18:
                    if item.get('country') == 'CN':
                        if item.get('verified'):
                            if item.get('score') > 60:
                                result.append({
                                    'name': item['name'],
                                    'age': item['age'],
                                    'email': item['email']
                                })
        return result
    
    def calculate_total(self, items):
        total = 0
        # 可以用sum()函数，没必要循环
        for item in items:
            total = total + item['price']
        return total
    
    def backup_database(self):
        # 使用shell命令，有命令注入风险
        os.system(f"cp {self.db_path} /backup/backup.db")
        return True


def find_user(users, name):
    # 可以用字典，没必要线性查找
    for user in users:
        if user['name'] == name:
            return user
    return None
