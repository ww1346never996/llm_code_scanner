import os

class CLIView:
    def display_welcome(self):
        print("====================================")
        print("  欢迎使用 LLM 项目代码扫描工具  ")
        print("====================================")

    def get_main_command(self):
        return input("请选择操作: (scan / ask / exit): ").strip().lower()

    def get_scan_path(self):
        path = input("请输入要扫描的项目目录路径: ").strip()
        if not os.path.isdir(path):
            self.display_error("无效的目录路径，请重新输入。")
            return None
        return path

    def get_question(self):
        return input("\n请输入你关于代码库的问题: ").strip()

    def display_answer(self, answer: str):
        print("\n💡 AI分析结果:\n" + "="*20)
        print(answer)
        print("="*20 + "\n")

    def display_message(self, message: str):
        print(f"\n[INFO] {message}\n")

    def display_error(self, error: str):
        print(f"\n[ERROR] {error}\n")

    def display_exit(self):
        print("\n感谢使用，再见！")