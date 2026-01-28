import os
from pathlib import Path
#提供路径处理类，调用函数对于路径进行操作
from typing import Dict, Any,Optional
#typing模块中的类星体是，Dict-用于标注字典类型的类型提示，Any-表示任意类型的类型提示
#Optional-表示可选的类型工具
class Setting:
    """全局配置管理"""
    def __init__(self):
        self.BASE_DIR = Path(__file__).parent.parent
        #__file__当前执行脚本的绝对路径
        #Path(__file__)将字符串路径转换为 Path 对象进行面向对象操作
        #parent获取父级目录

        #模型配置
        self.model_name="phi3:mini"
        self.OLLAMA_HOST = "http://localhost:11434"
        self.OLLAMA_PORT = 11434

        #API端点
        self.OLLAMA_API_GENERATE = f"{self.OLLAMA_HOST}/api/generate"
        self.OLLAMA_API_TAGS = f"{self.OLLAMA_HOST}/api/tags"
        #配置 Ollama 的文本生成 API 端点，使用 f-string 字符串格式化将基础主机地址与 API 路径拼接
        #配置 Ollama 的模型标签 API 端点，使用 f-string 字符串格式化将基础主机地址与 API 路径拼接

        #对话参数
        self.MAX_HISTORY = 20
        self.TEMPERATURE = 0.3
        #控制生辰文本的随机性，影响输出的创造性和多样性
        self.TOP_P = 0.9
        #核采样参数，控制模型在生成过程中考虑的概率分布范围

        #文件路径，模型数据的存储位置
        self.DATA_DIR = self.BASE_DIR / "data"#记录基础数据
        self.CHAT_HISTORY_DIR = self.DATA_DIR / "chat_history"#记录对话历史记录
        self.KNOWLEDGE_DIR = self.DATA_DIR / "knowledge"#存储知识库相关文件的目录
        self.LOGS_DIR = self.BASE_DIR / "logs"#对话日志记录

        # 确保目录存在
        self._init_directories()

    def _init_directories(self):
        """初始化项目目录结构，有的就是直接使用，没有的目录就进行创建"""
        # 任务：请用for循环重写这部分，避免重复代码
        self.DATA_DIR.mkdir(exist_ok=True)
        self.CHAT_HISTORY_DIR.mkdir(exist_ok=True)
        self.KNOWLEDGE_DIR.mkdir(exist_ok=True)
        self.LOGS_DIR.mkdir(exist_ok=True)


    def update_from_dict(self, config_dict: Dict[str, Any]):
        """从字典更新配置"""
        for key, value in config_dict.items():
            if hasattr(self, key.upper()):
                setattr(self, key.upper(), value)

# 创建全局实例 - 单例模式的好处是什么？
settings = Setting()#文件中存在类名不匹配的问题