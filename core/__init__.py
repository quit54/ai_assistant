#当前文件用于识别当前目录为一个Python软件包（package）
from .assistant import PersonalAssistant, AIChatException
__all__ = ['PersonalAssistant', 'AIChatException']