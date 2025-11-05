from scanner.model import CodebaseModel
from view import CLIView

class CodePresenter:
    def __init__(self, model: CodebaseModel, view: CLIView):
        self.model = model
        self.view = view

    def run(self):
        self.view.display_welcome()
        while True:
            command = self.view.get_main_command()
            
            if command == "scan":
                self.handle_scan()
            elif command == "ask":
                self.handle_ask()
            elif command == "exit":
                self.view.display_exit()
                break
            else:
                self.view.display_error("无效的命令，请输入 'scan', 'ask', 或 'exit'.")

    def handle_scan(self):
        path = self.view.get_scan_path()
        if path:
            self.view.display_message(f"准备扫描项目: {path}")
            try:
                self.model.scan_and_embed_project(path)
                self.view.display_message("项目扫描成功完成！")
            except Exception as e:
                self.view.display_error(f"扫描过程中发生错误: {e}")

    def handle_ask(self):
        question = self.view.get_question()
        if question:
            try:
                answer = self.model.query_codebase(question)
                print(answer)
                self.view.display_answer(answer)
            except Exception as e:
                self.view.display_error(f"查询过程中发生错误: {e}")
