"""
配置文件 - Python学习冒险系统
"""

import os

class Config:
    """系统配置"""
    
    # 基础配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'python-learning-secret-key-2024'
    DEBUG = True
    HOST = 'localhost'
    PORT = 5000
    
    # 路径配置
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    USER_CODE_DIR = os.path.join(BASE_DIR, 'user_code')
    ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
    
    # 安全配置
    CODE_EXECUTION_TIMEOUT = 10  # 代码执行超时时间(秒)
    MAX_MEMORY_USAGE = 100 * 1024 * 1024  # 最大内存使用(100MB)
    MAX_CODE_LENGTH = 5000  # 最大代码长度
    
    # 学习配置
    AUTO_SAVE_INTERVAL = 30  # 自动保存间隔(秒)
    DEFAULT_SCENARIO = 'data_detective'  # 默认学习场景
    
    @staticmethod
    def init_app(app):
        """初始化应用配置"""
        # 确保必要的目录存在
        directories = [
            Config.DATA_DIR,
            Config.USER_CODE_DIR,
            Config.ASSETS_DIR,
            os.path.join(Config.USER_CODE_DIR, 'data_detective'),
            os.path.join(Config.ASSETS_DIR, 'sample_data')
        ]
        
        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
                print(f"✅ 创建目录: {directory}")