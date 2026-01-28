"""
AI助手主程序
思考：一个好的命令行界面应该有哪些特性？
"""
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent))

from core import PersonalAssistant


def print_help():
    """显示帮助信息"""
    print("\n" + "=" * 50)
    print("🤖 个人AI助手 - 命令列表")
    print("=" * 50)
    print("  chat <消息>      - 与助手对话")
    print("  learn <键> <值> - 让助手学习新知识")
    print("  knowledge       - 查看已学知识")
    print("  clear           - 清空当前对话历史")
    print("  status          - 查看助手状态")
    print("  help            - 显示此帮助")
    print("  exit            - 退出程序")
    print("=" * 50)


def main():
    """主函数"""
    print("🚀 正在启动个人AI助手...")

    # 初始化助手
    try:
        assistant = PersonalAssistant(name="小智")
        print(f"✅ 助手 '{assistant.name}' 初始化完成")
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        return

    print_help()

    # 主循环
    while True:
        try:
            # 获取用户输入
            user_input = input("\n主人，请吩咐我~: ").strip()

            if not user_input:
                continue

            # 处理命令
            if user_input.lower() == 'exit':
                print("👋 再见！")
                break

            elif user_input.lower() == 'help':
                print_help()

            elif user_input.lower() == 'knowledge':
                if assistant.personal_knowledge:
                    print("\n📚 助手已学习的知识:")
                    for key, value in assistant.personal_knowledge.items():
                        print(f"  {key}: {value}")
                else:
                    print("助手还没有学习任何知识。")

            elif user_input.lower() == 'status':
                print(f"\n📊 助手状态:")
                print(f"  名称: {assistant.name}")
                print(f"  模型: {assistant.model_name}")
                print(f"  对话历史: {len(assistant.conversation_history) // 2} 轮")
                print(f"  个人知识: {len(assistant.personal_knowledge)} 条")
                if assistant.last_error:
                    print(f"  最后错误: {assistant.last_error}")

            elif user_input.lower() == 'clear':
                assistant.conversation_history.clear()
                print("🗑️ 已清空当前对话历史")

            elif user_input.lower().startswith('learn '):
                # 解析学习命令
                parts = user_input[6:].split(' ', 1)
                if len(parts) == 2:
                    key, value = parts
                    if assistant.learn_fact(key, value):
                        print(f"✅ 已学习: {key} = {value}")
                    else:
                        print(f"❌ 学习失败")
                else:
                    print("❌ 用法: learn <键> <值>")

            elif user_input.lower().startswith('chat '):
                message = user_input[5:]
                response = assistant.chat(message)
                print(f"\n助手: {response}")

            else:
                # 默认当作普通对话处理
                response = assistant.chat(user_input)
                print(f"\n助手: {response}")

        except KeyboardInterrupt:
            print("\n\n⚠️ 检测到中断，正在退出...")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            print("输入 'help' 查看命令列表")


if __name__ == "__main__":
    main()