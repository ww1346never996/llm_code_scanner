import os
from dotenv import load_dotenv
from scanner.model import CodebaseModel
from view import CLIView
from presenter import CodePresenter

def main():
    # 实例化 MVC/MCP 组件
    model = CodebaseModel()
    view = CLIView()
    presenter = CodePresenter(model, view)
    
    # 启动应用
    presenter.run()

if __name__ == "__main__":
    main()