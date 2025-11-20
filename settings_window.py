#!/usr/bin/env python3
"""
简化设置窗口
只管理核心发布功能的配置
"""

import tkinter as tk
import sys
from tkinter import ttk, messagebox
from src.unified_config_manager import UnifiedConfigManager


class SettingsWindow:
    """简化设置窗口 - 只包含核心发布配置"""
    
    def __init__(self, parent):
        self.parent = parent
        self.config_mgr = UnifiedConfigManager()
        
        # 创建窗口
        self.window = tk.Toplevel(parent)
        self.window.title("⚙️ 设置")
        self.window.geometry("700x500")
        self.window.resizable(False, False)
        
        # 背景色
        self.window.configure(bg='#F5F5F7')
        
        # 使窗口置顶
        self.window.transient(parent)
        self.window.grab_set()
        
        # 设置样式
        self.setup_styles()
        
        # 创建UI
        self.create_widgets()
        
        # 加载配置
        self.load_config()
        
        # 居中显示
        self.center_window()
    
    def center_window(self):
        """窗口居中"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        """设置样式"""
        style = ttk.Style()
        style.theme_use('aqua' if sys.platform == 'darwin' else 'clam')
        
        # 配色
        style.configure('TFrame', background='#F5F5F7')
        style.configure('TLabel', background='#FFFFFF', foreground='#1D1D1F',
                       font=('微软雅黑', 10))
        style.configure('TLabelframe', background='#FFFFFF', borderwidth=1, relief='solid')
        style.configure('TLabelframe.Label', background='#FFFFFF', foreground='#1D1D1F',
                       font=('微软雅黑', 11, 'bold'))
        
        # 输入框样式
        style.configure('TEntry', fieldbackground='#F5F5F7', foreground='#1D1D1F',
                       insertcolor='#007AFF', borderwidth=1, relief='solid')
        
        # 按钮样式
        style.configure('TButton', background='#007AFF', foreground='#FFFFFF',
                       font=('微软雅黑', 10, 'bold'),
                       borderwidth=0, relief='flat', padding=(16, 8))
        style.map('TButton', background=[('active', '#0051D5'), ('pressed', '#0051D5')])
    
    def create_widgets(self):
        """创建界面组件"""
        # 主容器
        main_frame = tk.Frame(self.window, bg='#F5F5F7')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # ===== GitHub 配置 =====
        github_frame = tk.LabelFrame(main_frame, text="  🔗 GitHub 配置  ", 
                                     bg='#FFFFFF', fg='#1D1D1F',
                                     font=('微软雅黑', 11, 'bold'),
                                     padx=15, pady=15)
        github_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Token
        tk.Label(github_frame, text="Personal Access Token:", 
                bg='#FFFFFF', fg='#1D1D1F', font=('微软雅黑', 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.github_token_var = tk.StringVar()
        github_token_entry = tk.Entry(github_frame, textvariable=self.github_token_var, 
                                      show="*", width=50, font=('Consolas', 10),
                                      bg='#F5F5F7', fg='#1D1D1F', insertbackground='#007AFF',
                                      relief=tk.FLAT, borderwidth=1)
        github_token_entry.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # 获取Token按钮
        get_token_btn = tk.Button(github_frame, text="🔑 获取 Token",
                                 bg='#007AFF', fg='#FFFFFF', font=('微软雅黑', 9),
                                 relief=tk.FLAT, padx=10, pady=4,
                                 cursor='hand2', command=self.open_github_token_page)
        get_token_btn.grid(row=0, column=2, padx=(10, 0))
        
        # Organization
        tk.Label(github_frame, text="组织名称 (可选):", 
                bg='#FFFFFF', fg='#1D1D1F', font=('微软雅黑', 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.github_org_var = tk.StringVar()
        github_org_entry = tk.Entry(github_frame, textvariable=self.github_org_var, 
                                    width=50, font=('微软雅黑', 10),
                                    bg='#F5F5F7', fg='#1D1D1F', insertbackground='#007AFF',
                                    relief=tk.FLAT, borderwidth=1)
        github_org_entry.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(10, 0), columnspan=2)
        
        tk.Label(github_frame, text="💡 留空则发布到个人账户", 
                bg='#FFFFFF', fg='#86868B', font=('微软雅黑', 9)).grid(row=2, column=1, sticky=tk.W, columnspan=2, padx=(10, 0))
        
        # ===== PyPI 配置 =====
        pypi_frame = tk.LabelFrame(main_frame, text="  📦 PyPI 配置  ", 
                                   bg='#FFFFFF', fg='#1D1D1F',
                                   font=('微软雅黑', 11, 'bold'),
                                   padx=15, pady=15)
        pypi_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(pypi_frame, text="镜像源 (加速下载):", 
                bg='#FFFFFF', fg='#1D1D1F', font=('微软雅黑', 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.pypi_mirror_var = tk.StringVar(value="https://pypi.tuna.tsinghua.edu.cn/simple")
        pypi_mirror_entry = tk.Entry(pypi_frame, textvariable=self.pypi_mirror_var, 
                                     width=50, font=('微软雅黑', 10),
                                     bg='#F5F5F7', fg='#1D1D1F', insertbackground='#007AFF',
                                     relief=tk.FLAT, borderwidth=1)
        pypi_mirror_entry.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        tk.Label(pypi_frame, text="💡 推荐使用清华镜像源加速", 
                bg='#FFFFFF', fg='#86868B', font=('微软雅黑', 9)).grid(row=1, column=1, sticky=tk.W, padx=(10, 0))
        
        # ===== 按钮区域 =====
        button_frame = tk.Frame(main_frame, bg='#F5F5F7')
        button_frame.pack(fill=tk.X, pady=(15, 0))
        
        # 保存按钮
        save_btn = tk.Button(button_frame, text="💾 保存配置",
                            bg='#007AFF', fg='#FFFFFF', font=('微软雅黑', 11, 'bold'),
                            relief=tk.FLAT, padx=30, pady=10,
                            cursor='hand2', command=self.save_config)
        save_btn.pack(side=tk.RIGHT, padx=5)
        
        # 取消按钮
        cancel_btn = tk.Button(button_frame, text="取消",
                              bg='#86868B', fg='#FFFFFF', font=('微软雅黑', 11),
                              relief=tk.FLAT, padx=30, pady=10,
                              cursor='hand2', command=self.window.destroy)
        cancel_btn.pack(side=tk.RIGHT, padx=5)
        
        # 测试连接按钮
        test_btn = tk.Button(button_frame, text="🔍 测试 GitHub 连接",
                            bg='#34C759', fg='#FFFFFF', font=('微软雅黑', 10),
                            relief=tk.FLAT, padx=20, pady=10,
                            cursor='hand2', command=self.test_github_connection)
        test_btn.pack(side=tk.LEFT, padx=5)
    
    def load_config(self):
        """加载配置"""
        config = self.config_mgr.load_config()
        
        # GitHub
        self.github_token_var.set(config.get("github", {}).get("token", ""))
        self.github_org_var.set(config.get("github", {}).get("org_name", ""))
        
        # PyPI
        self.pypi_mirror_var.set(config.get("pypi", {}).get("mirror_url", "https://pypi.tuna.tsinghua.edu.cn/simple"))
    
    def save_config(self):
        """保存配置"""
        config = self.config_mgr.load_config()
        
        # GitHub
        if "github" not in config:
            config["github"] = {}
        config["github"]["token"] = self.github_token_var.get().strip()
        config["github"]["org_name"] = self.github_org_var.get().strip()
        
        # PyPI
        if "pypi" not in config:
            config["pypi"] = {}
        config["pypi"]["mirror_url"] = self.pypi_mirror_var.get().strip()
        
        # 保存
        self.config_mgr.save_config(config)
        
        messagebox.showinfo("成功", "✅ 配置已保存！", parent=self.window)
        self.window.destroy()
    
    def open_github_token_page(self):
        """打开 GitHub Token 获取页面"""
        import webbrowser
        webbrowser.open("https://github.com/settings/tokens/new?description=RepoFlow&scopes=repo,workflow,write:packages")
        messagebox.showinfo("提示", 
                          "已在浏览器中打开 GitHub Token 创建页面\n\n"
                          "所需权限：\n"
                          "• repo (完整仓库访问)\n"
                          "• workflow (工作流)\n"
                          "• write:packages (包发布)",
                          parent=self.window)
    
    def test_github_connection(self):
        """测试 GitHub 连接"""
        token = self.github_token_var.get().strip()
        if not token:
            messagebox.showwarning("警告", "请先输入 GitHub Token", parent=self.window)
            return
        
        try:
            from github import Github
            g = Github(token)
            user = g.get_user()
            messagebox.showinfo("成功", 
                              f"✅ GitHub 连接成功！\n\n"
                              f"用户名: {user.login}\n"
                              f"邮箱: {user.email or '未设置'}",
                              parent=self.window)
        except Exception as e:
            messagebox.showerror("错误", 
                               f"❌ GitHub 连接失败\n\n"
                               f"错误信息: {str(e)}",
                               parent=self.window)


if __name__ == "__main__":
    # 测试设置窗口
    root = tk.Tk()
    root.withdraw()
    SettingsWindow(root)
    root.mainloop()
