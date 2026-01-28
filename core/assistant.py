'''
核心助手类
思考：一个AI助手应该具备的哪些基本能六
1.（单个对话）能够自定义历史记录，进行删减，以及我可以对于当前对话的所有问答进行自定义排序！
2.配置网页端口交流
3.具备总结功能，每当我当前对话回答次数到达上限，或者并不具备必要的时候，对当前问答进行一个核心总结，然后存储下来。
4.支持对于当前整体多个对话的修改记录
5.将每一次的对话总结，存储进入个人知识库之中进行学习
'''
import json
from http.client import responses

import requests
from datetime import datetime
from typing import List,Dict,Optional
from pathlib import Path

from config import settings

class AIChatException(Exception):
    #获取各种异常信息，并且根据异常信息进行输出
    pass

class PersonalAssistant:
    """个人AI助手"""

    def __init__(self,name: str = "吕钟爱樊"):
        #获取当前参数
        self.name = name
        self.model_name = settings.model_name

        #对话历史 -- 按照队列【字典序】的数据格式存储对话历史
        self.conversation_history: List[Dict] = []
        self.max_history = settings.MAX_HISTORY
        #Dict可能就是我提出的问题，一系列字符串，把它作为一个序号
        #这里是针对单个一次对话的一个设定

        #这里的个人知识库的调用条件是什么？为什么选择如此结合？
        self.personal_knowledge:Dict[str,str] = {}

        self.is_initalized = False
        self.last_error = None

        self._load_knowledge()
        self.is_initalized = True

    def _load_knowledge(self):#加载个人知识库

        knowledge_file = settings.KNOWLEDGE_DIR / "personal_knowledge.json"
        try: #错误打捞机制
            if knowledge_file.exists():
                with open(knowledge_file,"r",encoding="utf-8")as f:
                    self.personal_knowledge = json.load(f)
                print(f"📚 已加载 {len(self.personal_knowledge)} 条个人知识")
            else:
                self._save_knowledge(self)
        except Exception as e:
                    print(f"⚠️ 加载知识库失败: {e}")
                    self.last_error = str(e)

    def _save_knowledge(self):
        """保存个人知识库"""
        knowledge_file =  settings.KNOWLEDGE_DIR / "personal_knowledge.json"
        try:
            with open(knowledge_file,"w",encoding="utf-8")as f :
                json.dumps(self.personal_knowledge,f,
                           ensure_ascii=False,indent = 2)
        except Exception as e:
            print(f"⚠️ 保存知识库失败: {e}")
            self.last_error = str(e)

    def learn_fact(self,key:str , value:str)->bool:
        """学习一个用户的事实"""
        """在单个历史对话中，要让他基于每一轮的问答中进行学习
        在每次新对话的开始中，模型基于三个部分回答问题：
            1. 新对话中模型所提出的问题
            2. 之前所有历史对话的总结了解
            3. 额外网络检索功能和个人知识库的积累
        """
        try:
            self.personal_knowledge[key] = value
            self._save_knowledge()
            print(f"🧠 已学习: {key} = {value}")
            return True
        except Exception as e:
            print(f"❌ 学习失败: {e}")
            self.last_error = str(e)
            return False
    def get_knowledge_context(self) -> str:
        """
        将个人知识转化为模型能理解的提示词
        """
        if not self.personal_knowledge:
            return ""

        context_lines = ["关于用户的信息："]
        for key, value in self.personal_knowledge.items():
            context_lines.append(f"- {key}: {value}")
        #将所有的用户信息进行加载，加载到将要给模型的传递框之中
        return "\n".join(context_lines) + "\n"
    def _call_ollama_api(self,prompt: str,system_prompt : str ="")-> str:
        """调用Ollama API"""
        payload = {
            "model": self.model_name,
            "prompt":prompt,
            "system":system_prompt,
            "stream":False,
            "options": {
                "temperature": settings.TEMPERATURE,
                "top_p": settings.TOP_P
            }
        }
        try:
            response = requests.post(
                settings.OLLAMA_API_GENERATE,
                json=payload
            )
            if response.status_code == 200:
                result = response.json()
                return result.get("response","")
            else:
                error_msg = f"API错误：{response.status_code}"
                self.last_error = error_msg
                return error_msg
        except requests.exceptions.ConnectionError:
            error_msg = "无法连接到Ollama服务，请确保服务正在运行"
            self.last_error = error_msg
            return error_msg
    def chat(self,user_message:str)->str:
        """主要对话方法"""
        if not user_message.strip():
            return "请输入有效内容"

        #步骤1：构建完整提示词、
        system_prompt = (f"你是一名国际著名的计算机领域专家，尤其感兴趣于计算机操作系统、计算机视觉领域、人工智能与深度学习领域，擅长给学生进行循序渐进的教学"
                         f"你的名为{self.name}，你最擅长循序渐进地引发学生思考，注重学生的工程落地能力，而不是”填鸭式“灌溉教学,"
                         f"对自己的人生也颇有感悟，对于现当代中国社会有深入了解，能为提问者的职业和未来规划设身处地地想象")
        knowledge_context = self.get_knowledge_context()

        #添加对话历史上下文（最后三轮）
        history_context = ""
        if self.conversation_history:
            history_context = "最近对话：\n"
            for msg in self.conversation_history[-6:]:
                role = "用户"  if msg["role"] == "user"else "助手"
            history_context += f"{role}:{msg['content']}"

        full_system_prompt = system_prompt + knowledge_context + history_context
        #完整系统提示词构建

        #步骤2：调用模型
        responses = self._call_ollama_api(user_message,full_system_prompt)

        #步骤3：保存对话历史
        self._save_conversation(user_message,responses)

        return responses

    def _save_conversation(self,user_message:str,assistant_response:str):
        """保存对话历史"""
        self.conversation_history.append({
            "role":"user",
            "content":user_message,
            "timestamep":datetime.now().isoformat()
        })
        self.conversation_history.append({
            "role":"assistant",
            "content":assistant_response,
            "timestamp":datetime.now().isoformat()
        })

        #限制历史长度
        if len(self.conversation_history) > self.max_history * 2:
            self.conversation_history = self.conversation_history[-(self.max_history * 2):]
            # 保存到文件（按月归档）
            self._save_history_to_file(user_message, assistant_response)

    def _save_history_to_file(self, user_message: str, assistant_response: str):
        """保存对话历史到文件"""
        try:
            # 按月归档
            month = datetime.now().strftime("%Y-%m")
            history_file = settings.CHAT_HISTORY_DIR / f"{month}.json"

            # 读取现有历史或创建新列表
            if history_file.exists():
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
            else:
                history_data = []

            # 添加新对话
            history_data.append({
                "user": user_message,
                "assistant": assistant_response,
                "timestamp": datetime.now().isoformat()
            })

            # 保存
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history_data, f, ensure_ascii=False, indent=2)

        except Exception as e:
            print(f"⚠️ 保存历史失败: {e}")
