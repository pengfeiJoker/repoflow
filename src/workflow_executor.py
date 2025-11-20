#!/usr/bin/env python3
"""
工作流执行器 - 核心发布功能
"""

from pathlib import Path
from typing import Dict, Any

from src.github_manager import GitHubManager
from src.git_manager import GitManager
from src.secret_scanner import SecretScanner
from src.pipeline_generator import PipelineGenerator
from src.unified_config_manager import UnifiedConfigManager


class WorkflowExecutor:
    """工作流执行器 - 只包含核心发布功能"""
    
    def __init__(self, config_mgr: UnifiedConfigManager):
        self.config_mgr = config_mgr
        self.config = config_mgr.load_config()
        
        # 初始化管理器
        self.github_manager = None
        self.git_manager = None
        
        # 项目信息
        self.project_path = None
        self.repo_name = None
        self.org_name = None
        self.version = "1.0.0"
        self.github_repo_url = None
        self.package_name = None
        self.package_type = None
    
    def execute(self, project_path: str, repo_name: str, org_name: str = "", version: str = "1.0.0"):
        """
        执行完整的发布流程
        
        Args:
            project_path: 项目路径
            repo_name: 仓库名称
            org_name: 组织名称（可选）
            version: 版本号
        """
        self.project_path = Path(project_path)
        self.repo_name = repo_name
        self.org_name = org_name
        self.version = version
        self.package_name = repo_name  # 默认包名=仓库名
        
        print(f"\n{'='*70}")
        print(f"🚀 开始发布流程")
        print(f"{'='*70}")
        print(f"📁 项目路径: {self.project_path}")
        print(f"📦 仓库名称: {self.repo_name}")
        print(f"🔗 组织名称: {self.org_name or '(个人账户)'}")
        print(f"🏷️  版本号: {self.version}")
        print(f"{'='*70}\n")
        
        try:
            # 步骤 1: 扫描项目（检查敏感信息）
            self.step_scan_project()
            
            # 步骤 2: 创建 GitHub 仓库
            self.step_create_repo()
            
            # 步骤 3: 生成 CI/CD Pipeline
            self.step_generate_pipeline()
            
            # 步骤 4: 推送代码到 GitHub
            self.step_push_code()
            
            # 步骤 5: 触发发布（创建 Tag）
            self.step_trigger_publish()
            
            print(f"\n{'='*70}")
            print(f"✅ 发布流程全部完成！")
            print(f"{'='*70}")
            print(f"🎉 仓库地址: {self.github_repo_url}")
            print(f"📦 GitHub Actions 将自动发布包到对应的包管理平台")
            print(f"🔗 查看发布进度: {self.github_repo_url}/actions")
            print(f"{'='*70}\n")
            
            return True
            
        except Exception as e:
            print(f"\n{'='*70}")
            print(f"❌ 发布失败")
            print(f"{'='*70}")
            print(f"错误信息: {str(e)}")
            print(f"{'='*70}\n")
            raise
    
    def step_scan_project(self):
        """步骤1: 扫描项目（检查敏感信息）"""
        print(f"\n{'='*60}")
        print(f"步骤 1/5: 扫描项目")
        print(f"{'='*60}")
        
        scanner = SecretScanner()
        print(f"📁 扫描路径: {self.project_path}")
        
        secrets = scanner.scan_directory(self.project_path)
        
        if secrets:
            print(f"❌ 发现 {len(secrets)} 个敏感信息！")
            for secret in secrets:
                print(f"  - {secret['type']} 在 {secret['file']}")
            raise Exception("发现敏感信息，请删除后重试")
        
        print(f"✅ 未发现敏感信息")
        print(f"✅ 扫描完成\n")
    
    def step_create_repo(self):
        """步骤2: 创建 GitHub 仓库"""
        print(f"\n{'='*60}")
        print(f"步骤 2/5: 创建 GitHub 仓库")
        print(f"{'='*60}")
        
        github_token = self.config.get("github", {}).get("token", "")
        if not github_token:
            raise Exception("未配置 GitHub Token，请先在设置中配置")
        
        print(f"🔗 组织: {self.org_name or '(个人账户)'}")
        print(f"📦 仓库: {self.repo_name}")
        print(f"🌐 连接 GitHub API...")
        
        github_mgr = GitHubManager(github_token)
        
        print(f"📝 创建仓库...")
        repo_url, is_new = github_mgr.create_repository(
            org_name=self.org_name,
            repo_name=self.repo_name,
            description=f"{self.repo_name} - 自动发布",
            private=False
        )
        
        self.github_repo_url = repo_url
        
        if is_new:
            print(f"✅ 仓库创建成功")
        else:
            print(f"ℹ️  仓库已存在")
        
        print(f"🔗 仓库地址: {repo_url}")
        print(f"✅ 步骤完成\n")
    
    def step_generate_pipeline(self):
        """步骤3: 生成 CI/CD Pipeline"""
        print(f"\n{'='*60}")
        print(f"步骤 3/5: 生成 CI/CD Pipeline")
        print(f"{'='*60}")
        
        from src.project_detector import ProjectDetector
        
        # 检测项目类型
        detector = ProjectDetector(self.project_path)
        info = detector.detect()
        project_type = info.get("type", "unknown").lower()
        
        # 保存项目信息
        self.package_type = project_type
        self.package_name = info.get("package_name", self.repo_name)
        
        print(f"🔍 项目类型: {project_type}")
        print(f"📦 包名称: {self.package_name}")
        
        # 创建生成器
        generator = PipelineGenerator()
        
        # 根据类型生成
        if project_type == "python":
            print(f"📝 生成 PyPI 发布工作流...")
            generator.generate('pypi', self.project_path)
            print(f"✅ PyPI Pipeline 已生成")
        elif project_type == "node.js":
            print(f"📝 生成 NPM 发布工作流...")
            generator.generate('npm', self.project_path)
            print(f"✅ NPM Pipeline 已生成")
        elif project_type == "docker":
            print(f"📝 生成 Docker 发布工作流...")
            generator.generate('docker', self.project_path)
            print(f"✅ Docker Pipeline 已生成")
        else:
            print(f"⚠️  未识别的项目类型: {project_type}")
            print(f"💡 请确保项目包含以下文件之一:")
            print(f"   • setup.py 或 pyproject.toml (Python)")
            print(f"   • package.json (Node.js)")
            print(f"   • Dockerfile (Docker)")
            raise Exception(f"不支持的项目类型: {project_type}")
        
        print(f"📁 文件位置: .github/workflows/")
        print(f"✅ 步骤完成\n")
    
    def step_push_code(self):
        """步骤4: 推送代码到 GitHub"""
        print(f"\n{'='*60}")
        print(f"步骤 4/5: 推送代码到 GitHub")
        print(f"{'='*60}")
        
        if not self.github_repo_url:
            raise Exception("未找到 GitHub 仓库 URL")
        
        github_token = self.config.get("github", {}).get("token", "")
        
        print(f"📁 项目路径: {self.project_path}")
        print(f"🔗 远程地址: {self.github_repo_url}")
        print(f"🏷️  版本标签: v{self.version}")
        
        git_mgr = GitManager(self.project_path, github_token)
        
        print(f"📤 初始化 Git 仓库...")
        print(f"📤 添加远程仓库...")
        print(f"📤 提交并推送代码...")
        
        git_mgr.init_and_push(self.github_repo_url, push_tags=False)
        
        print(f"✅ 代码推送成功")
        print(f"✅ 步骤完成\n")
    
    def step_trigger_publish(self):
        """步骤5: 触发发布（创建 Tag）"""
        print(f"\n{'='*60}")
        print(f"步骤 5/5: 触发发布")
        print(f"{'='*60}")
        
        print(f"🏷️  创建版本标签: v{self.version}")
        
        github_token = self.config.get("github", {}).get("token", "")
        git_mgr = GitManager(self.project_path, github_token)
        
        try:
            print(f"📤 推送标签到 GitHub...")
            git_mgr.create_and_push_tag(f"v{self.version}", f"Release v{self.version}")
            
            print(f"✅ 标签推送成功")
            print(f"🚀 GitHub Actions 已自动触发")
            print(f"")
            print(f"📊 查看发布进度:")
            if self.org_name:
                print(f"   https://github.com/{self.org_name}/{self.repo_name}/actions")
            else:
                print(f"   {self.github_repo_url}/actions")
            print(f"")
            print(f"💡 发布通常需要 2-5 分钟完成")
            
        except Exception as e:
            if "已经存在" in str(e) or "already exists" in str(e).lower():
                print(f"ℹ️  标签 v{self.version} 已存在")
                print(f"💡 请使用不同的版本号重新发布")
            else:
                raise
        
        print(f"✅ 步骤完成\n")
    
    def get_summary(self) -> Dict[str, Any]:
        """获取执行摘要"""
        return {
            "project_path": str(self.project_path),
            "repo_name": self.repo_name,
            "org_name": self.org_name,
            "version": self.version,
            "github_repo_url": self.github_repo_url,
            "package_name": self.package_name,
            "package_type": self.package_type
        }
