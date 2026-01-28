import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent))

from config import settings


def test_settings():
    """测试配置系统"""
    print("🔧 测试配置系统")
    print(f"项目根目录: {settings.BASE_DIR}")
    print(f"模型名称: {settings.model_name}")
    print(f"数据目录: {settings.DATA_DIR}")
    print(f"目录是否存在: {settings.DATA_DIR.exists()}")

    # 思考：为什么需要检查目录是否存在？
    # 如果不存在会有什么问题？


if __name__ == "__main__":
    test_settings()