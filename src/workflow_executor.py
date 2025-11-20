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
from src.package_fetcher import PackageFetcher
from src.unified_config_manager import UnifiedConfigManager
import json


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
        
        # 进度回调
        self.progress_callback = None
    
    def set_project_info(self, project_path: str, repo_name: str, version: str, org_name: str = ""):
        """
        设置项目信息（供 GUI 调用）
        
        Args:
            project_path: 项目路径
            repo_name: 仓库名称（会自动添加 bach- 前缀）
            version: 版本号
            org_name: 组织名称（可选，如果不提供则从配置读取）
        """
        self.project_path = Path(project_path)
        
        # 处理仓库名（GitHub 仓库名不能包含 @scope/）
        # 如果包含 @scope/，去掉 scope 只保留包名
        if '@' in repo_name:
            # @scope/package → package
            parts = repo_name.split('/', 1)
            if len(parts) == 2:
                repo_name = parts[1]  # 只取包名部分
        
        # 自动为仓库名添加 bach- 前缀
        if not repo_name.startswith('bach-'):
            original_repo_name = repo_name
            self.repo_name = f"bach-{repo_name}"
            print(f"")
            print(f"📝 原仓库名: {original_repo_name}")
            print(f"✨ 新仓库名: {self.repo_name} (自动添加前缀)")
        else:
            self.repo_name = repo_name
            print(f"📝 仓库名: {self.repo_name} (已有前缀)")
        
        self.version = version
        
        # 如果没有提供 org_name，从配置中读取
        if not org_name:
            org_name = self.config.get("github", {}).get("org_name", "")
        
        self.org_name = org_name
        self.package_name = None  # 包名会在检测项目时设置
    
    def set_progress_callback(self, callback):
        """设置进度回调函数"""
        self.progress_callback = callback
    
    def execute(self, project_path: str, repo_name: str, org_name: str = "", version: str = "1.0.0"):
        """
        执行完整的发布流程
        
        Args:
            project_path: 项目路径
            repo_name: 仓库名称（会自动添加 bach- 前缀）
            org_name: 组织名称（可选）
            version: 版本号
        """
        self.project_path = Path(project_path)
        
        # 处理仓库名（GitHub 仓库名不能包含 @scope/）
        if '@' in repo_name:
            # @scope/package → package
            parts = repo_name.split('/', 1)
            if len(parts) == 2:
                repo_name = parts[1]
        
        # 自动为仓库名添加 bach- 前缀
        if not repo_name.startswith('bach-'):
            self.repo_name = f"bach-{repo_name}"
        else:
            self.repo_name = repo_name
        
        self.org_name = org_name
        self.version = version
        self.package_name = None  # 包名会在检测项目时设置
        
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
            
            # 步骤 3.5: 检查并修复 NPM 包（仅 Node.js 项目）
            if self.package_type == "node.js":
                self.step_check_and_fix_npm_package()
            
            # 步骤 4: 推送代码到 GitHub
            self.step_push_code()
            
            # 步骤 5: 触发发布（创建 Tag）
            self.step_trigger_publish()
            
            print(f"\n{'='*70}")
            print(f"✅ 发布流程全部完成！")
            print(f"{'='*70}")
            print(f"🎉 仓库地址: {self.github_repo_url}")
            print(f"📦 项目类型: {self.package_type}")
            print(f"")
            print(f"⚠️  下一步：配置发布 Token")
            print(f"   请访问 GitHub 仓库的 Settings → Secrets and variables → Actions")
            print(f"   添加相应的 Token 后，GitHub Actions 将自动发布包")
            print(f"")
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
        original_package_name = info.get("package_name", self.repo_name)
        
        # 自动添加 bach- 前缀
        print(f"🔍 项目类型: {project_type}")
        print(f"📦 检测到的包名: {original_package_name}")
        
        if not original_package_name.startswith('bach-') and 'bach-' not in original_package_name:
            # 处理 scoped package（如 @scope/package）
            if original_package_name.startswith('@'):
                # @scope/package → @scope/bach-package
                parts = original_package_name.split('/', 1)  # 只分割第一个 /
                print(f"   检测到 scoped package")
                print(f"   Scope: {parts[0]}")
                print(f"   Name: {parts[1] if len(parts) > 1 else '(无)'}")
                
                if len(parts) == 2:
                    scope, name = parts
                    # 检查 name 是否已有 bach-
                    if not name.startswith('bach-'):
                        self.package_name = f"{scope}/bach-{name}"
                        print(f"✨ 新包名: {self.package_name}")
                    else:
                        self.package_name = original_package_name
                        print(f"✨ 包名已有前缀: {self.package_name}")
                else:
                    self.package_name = f"bach-{original_package_name}"
                    print(f"✨ 新包名: {self.package_name}")
            else:
                self.package_name = f"bach-{original_package_name}"
                print(f"✨ 新包名: {self.package_name}")
            
            # 立即修改配置文件中的包名
            self._update_package_name(original_package_name, self.package_name, project_type)
            
            # 移除测试配置，专注于发布
            if project_type == "node.js":
                self._remove_test_config()
                self._remove_test_files()
                self._update_gitignore_for_tests()
        else:
            self.package_name = original_package_name
            print(f"📦 包名已有前缀: {self.package_name}")
            
            # 即使已有前缀，也要清理测试配置
            if project_type == "node.js":
                print(f"🧹 开始清理测试配置...")
                self._remove_test_config()
                self._remove_test_files()
                self._update_gitignore_for_tests()
        
        # 创建生成器
        generator = PipelineGenerator()
        
        # 根据类型生成
        if project_type == "python":
            print(f"📝 生成 PyPI 发布工作流...")
            generator.generate('pypi', self.project_path)
            print(f"✅ PyPI Pipeline 已生成")
        elif project_type == "node.js":
            # NPM 项目需要先检查包名和版本
            print(f"📝 检查 NPM 包名和版本...")
            self._check_and_fix_npm_package()
            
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
    
    def step_check_and_fix_npm_package(self):
        """步骤3.5: 检查 NPM 包版本号"""
        print(f"\n{'='*60}")
        print(f"步骤 3.5/5: 检查 NPM 包版本号")
        print(f"{'='*60}")
        
        # 读取 package.json
        package_json_path = self.project_path / "package.json"
        if not package_json_path.exists():
            print(f"⚠️  未找到 package.json，跳过检查")
            return
        
        try:
            with open(package_json_path, 'r', encoding='utf-8') as f:
                package_data = json.load(f)
            
            current_name = package_data.get('name', '')
            current_version = package_data.get('version', '1.0.0')
            
            print(f"📦 包名: {current_name}")
            print(f"🏷️  当前版本: {current_version}")
            print(f"")
            print(f"🔍 检查 NPM 仓库...")
            
            # 检查版本号
            fetcher = PackageFetcher()
            availability = fetcher.check_npm_availability(current_name, current_version)
            
            if availability['name_available']:
                # 包名不存在，可以直接发布
                print(f"✅ 包名 '{current_name}' 可用（首次发布）")
                print(f"✅ 版本号 {current_version} 可用")
            else:
                # 包已存在，检查版本号
                print(f"ℹ️  包 '{current_name}' 已存在")
                
                if availability['version_available']:
                    print(f"✅ 版本号 {current_version} 可用")
                else:
                    # 版本号冲突，自动递增
                    print(f"⚠️  版本号 {current_version} 已存在")
                    new_version = self._increment_version(current_version)
                    print(f"💡 自动使用新版本号: {new_version}")
                    
                    package_data['version'] = new_version
                    self.version = new_version
                    
                    with open(package_json_path, 'w', encoding='utf-8') as f:
                        json.dump(package_data, f, indent=2, ensure_ascii=False)
                        f.write('\n')
                    
                    print(f"✅ 已更新版本号: {current_version} → {new_version}")
            
            print(f"✅ 步骤完成\n")
            
        except Exception as e:
            print(f"⚠️  检查失败: {str(e)}")
            print(f"💡 将继续发布流程\n")
    
    def _increment_version(self, version: str) -> str:
        """增加版本号的补丁版本"""
        try:
            parts = version.split('.')
            if len(parts) == 3:
                major, minor, patch = parts
                # 增加补丁版本号
                new_patch = int(patch) + 1
                return f"{major}.{minor}.{new_patch}"
            else:
                # 如果格式不标准，返回默认值
                return "1.0.1"
        except:
            return "1.0.1"
    
    def _update_package_name(self, old_name: str, new_name: str, project_type: str):
        """更新配置文件中的包名"""
        try:
            if project_type == "node.js":
                # 更新 package.json
                package_json_path = self.project_path / "package.json"
                if package_json_path.exists():
                    with open(package_json_path, 'r', encoding='utf-8') as f:
                        package_data = json.load(f)
                    
                    print(f"   原 package.json name: {package_data.get('name')}")
                    package_data['name'] = new_name
                    print(f"   新 package.json name: {new_name}")
                    
                    with open(package_json_path, 'w', encoding='utf-8') as f:
                        json.dump(package_data, f, indent=2, ensure_ascii=False)
                        f.write('\n')
                    
                    print(f"✅ 已更新 package.json 中的包名")
            
            elif project_type == "python":
                # 更新 setup.py
                setup_py_path = self.project_path / "setup.py"
                if setup_py_path.exists():
                    content = setup_py_path.read_text(encoding='utf-8')
                    # 替换 name= 参数
                    import re
                    content = re.sub(
                        r'name\s*=\s*["\']' + re.escape(old_name) + r'["\']',
                        f'name="{new_name}"',
                        content
                    )
                    setup_py_path.write_text(content, encoding='utf-8')
                    print(f"✅ 已更新 setup.py 中的包名")
                
                # 更新 pyproject.toml
                pyproject_path = self.project_path / "pyproject.toml"
                if pyproject_path.exists():
                    content = pyproject_path.read_text(encoding='utf-8')
                    # 替换 name = 参数
                    import re
                    content = re.sub(
                        r'name\s*=\s*["\']' + re.escape(old_name) + r'["\']',
                        f'name = "{new_name}"',
                        content
                    )
                    pyproject_path.write_text(content, encoding='utf-8')
                    print(f"✅ 已更新 pyproject.toml 中的包名")
        
        except Exception as e:
            print(f"⚠️  更新包名失败: {str(e)}")
            print(f"💡 请手动修改配置文件中的包名")
    
    def _remove_test_config(self):
        """移除 package.json 中的测试配置"""
        try:
            package_json_path = self.project_path / "package.json"
            if not package_json_path.exists():
                return
            
            with open(package_json_path, 'r', encoding='utf-8') as f:
                package_data = json.load(f)
            
            modified = False
            removed_scripts = []
            
            # 移除测试相关的 scripts
            if 'scripts' in package_data:
                # 测试相关的脚本
                test_keys = ['test', 'test:unit', 'test:integration', 'test:e2e', 'test:watch',
                           'jest', 'mocha', 'vitest', 'ava', 'cypress', 'e2e']
                
                # NPM 生命周期钩子（会在 install 时自动运行）
                lifecycle_hooks = ['prepare', 'prepublish', 'prepublishOnly', 'prepack', 
                                 'postpack', 'preinstall', 'postinstall']
                
                # 先移除测试相关脚本
                for key in test_keys:
                    if key in package_data['scripts']:
                        del package_data['scripts'][key]
                        removed_scripts.append(key)
                        modified = True
                
                # 移除生命周期钩子（避免在 CI 中运行不必要的脚本）
                for hook in lifecycle_hooks:
                    if hook in package_data['scripts']:
                        # 检查钩子是否包含测试或构建
                        script_content = package_data['scripts'][hook].lower()
                        if 'test' in script_content or 'build' in script_content:
                            del package_data['scripts'][hook]
                            removed_scripts.append(hook)
                            modified = True
                
                # 清理所有 build 脚本中的测试引用
                build_scripts = [key for key in package_data['scripts'].keys() 
                               if key.startswith('build')]
                
                import re
                for build_key in build_scripts:
                    build_script = package_data['scripts'][build_key]
                    original_script = build_script
                    
                    # 移除测试相关的命令
                    # 移除 "&& npm run test" 或 "npm run test &&"
                    build_script = re.sub(r'\s*&&\s*npm\s+run\s+test\s*', '', build_script)
                    build_script = re.sub(r'\s*npm\s+run\s+test\s*&&\s*', '', build_script)
                    build_script = re.sub(r'\s*&&\s*npm\s+test\s*', '', build_script)
                    build_script = re.sub(r'\s*npm\s+test\s*&&\s*', '', build_script)
                    
                    # 移除多个命令中的测试部分
                    build_script = re.sub(r'\s*&&\s*jest\s*', '', build_script)
                    build_script = re.sub(r'\s*&&\s*vitest\s*', '', build_script)
                    
                    if build_script.strip() != original_script.strip():
                        package_data['scripts'][build_key] = build_script.strip()
                        removed_scripts.append(f'{build_key} (移除test)')
                        modified = True
                
                # 如果 scripts 为空，移除整个 scripts 字段
                if not package_data['scripts']:
                    del package_data['scripts']
            
            # 移除测试相关的 devDependencies（保留构建工具）
            if 'devDependencies' in package_data:
                test_deps = [
                    'jest', 'mocha', 'chai', 'vitest', '@vitest/ui',
                    'jasmine', 'karma', 'ava', 'tape',
                    '@jest/globals', 'jest-environment-jsdom',
                    '@testing-library/react', '@testing-library/vue',
                    '@testing-library/jest-dom', 'ts-jest',
                    'enzyme', 'sinon', 'supertest',
                    'cypress', 'playwright', 'puppeteer'
                ]
                
                for dep in list(package_data['devDependencies'].keys()):
                    # 移除测试库
                    if any(test_lib in dep.lower() for test_lib in test_deps):
                        del package_data['devDependencies'][dep]
                        modified = True
                
                # 如果 devDependencies 为空，移除整个字段
                if not package_data['devDependencies']:
                    del package_data['devDependencies']
            
            if modified:
                with open(package_json_path, 'w', encoding='utf-8') as f:
                    json.dump(package_data, f, indent=2, ensure_ascii=False)
                    f.write('\n')
                
                print(f"🧹 已移除测试配置:")
                for script in removed_scripts:
                    print(f"   • {script}")
            
            # 清理 tsconfig.json 中的测试类型定义
            self._clean_tsconfig()
        
        except Exception as e:
            print(f"⚠️  移除测试配置失败: {str(e)}")
            # 不抛出异常，继续发布流程
    
    def _clean_tsconfig(self):
        """清理 tsconfig.json 中的测试类型定义"""
        try:
            tsconfig_path = self.project_path / 'tsconfig.json'
            if not tsconfig_path.exists():
                return
            
            with open(tsconfig_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析 JSON（支持注释）
            import re
            # 移除注释
            content_no_comments = re.sub(r'//.*?$', '', content, flags=re.MULTILINE)
            content_no_comments = re.sub(r'/\*.*?\*/', '', content_no_comments, flags=re.DOTALL)
            
            try:
                tsconfig = json.loads(content_no_comments)
            except:
                # 如果解析失败，直接用正则替换
                original_content = content
                # 移除 types 数组中的测试类型
                content = re.sub(r'"jest"[,]?\s*', '', content)
                content = re.sub(r'"@types/jest"[,]?\s*', '', content)
                content = re.sub(r'"vitest"[,]?\s*', '', content)
                content = re.sub(r'"@vitest/[^"]*"[,]?\s*', '', content)
                # 清理多余的逗号
                content = re.sub(r',\s*]', ']', content)
                content = re.sub(r',\s*,', ',', content)
                
                if content != original_content:
                    with open(tsconfig_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    print(f"🧹 已清理 tsconfig.json 中的测试类型")
                return
            
            # 清理 compilerOptions.types
            modified = False
            cleaned_items = []
            
            if 'compilerOptions' in tsconfig and 'types' in tsconfig['compilerOptions']:
                types_list = tsconfig['compilerOptions']['types']
                if isinstance(types_list, list):
                    # 移除测试相关的类型
                    test_types = ['jest', '@types/jest', 'vitest', '@vitest/ui', 'mocha', '@types/mocha',
                                'jasmine', '@types/jasmine', 'cypress', '@types/cypress']
                    original_length = len(types_list)
                    
                    removed_types = [t for t in types_list if any(test_type in t for test_type in test_types)]
                    
                    tsconfig['compilerOptions']['types'] = [
                        t for t in types_list 
                        if not any(test_type in t for test_type in test_types)
                    ]
                    
                    if len(tsconfig['compilerOptions']['types']) < original_length:
                        modified = True
                        cleaned_items.extend([f"types: {t}" for t in removed_types])
                    
                    # 如果 types 为空，移除这个字段
                    if not tsconfig['compilerOptions']['types']:
                        del tsconfig['compilerOptions']['types']
            
            # 只添加测试路径到 exclude（如果 exclude 存在）
            # 不要修改 include，保持原样
            if 'exclude' in tsconfig and isinstance(tsconfig['exclude'], list):
                test_excludes = ['**/*.test.ts', '**/*.test.js', '**/*.spec.ts', '**/*.spec.js']
                
                for exclude in test_excludes:
                    if exclude not in tsconfig['exclude']:
                        tsconfig['exclude'].append(exclude)
                        modified = True
                
                if modified:
                    cleaned_items.append(f"exclude: 测试文件")
            
            if modified:
                with open(tsconfig_path, 'w', encoding='utf-8') as f:
                    json.dump(tsconfig, f, indent=2, ensure_ascii=False)
                    f.write('\n')
                print(f"🧹 已清理 tsconfig.json:")
                for item in cleaned_items[:3]:  # 只显示前3个
                    print(f"   • {item}")
                if len(cleaned_items) > 3:
                    print(f"   • ... 还有 {len(cleaned_items) - 3} 项")
        
        except Exception as e:
            print(f"⚠️  清理 tsconfig.json 失败: {str(e)}")
            # 不抛出异常，继续发布流程
    
    def _remove_test_files(self):
        """移除测试文件和目录"""
        try:
            import shutil
            removed_items = []
            
            # 测试目录
            test_dirs = [
                'test', 'tests', '__tests__', 'spec', 'specs',
                '.nyc_output', 'coverage', '.coverage'
            ]
            
            for dir_name in test_dirs:
                test_dir = self.project_path / dir_name
                if test_dir.exists() and test_dir.is_dir():
                    shutil.rmtree(test_dir)
                    removed_items.append(f"📁 {dir_name}/")
            
            # 测试配置文件
            test_configs = [
                'jest.config.js', 'jest.config.ts', 'jest.config.json',
                'vitest.config.js', 'vitest.config.ts',
                '.mocharc.js', '.mocharc.json', 'mocha.opts',
                'karma.conf.js', 'jasmine.json',
                'cypress.config.js', 'playwright.config.js',
                '.nycrc', '.nycrc.json',
                'ava.config.js'
            ]
            
            for config_file in test_configs:
                config_path = self.project_path / config_file
                if config_path.exists() and config_path.is_file():
                    config_path.unlink()
                    removed_items.append(f"📄 {config_file}")
            
            # 移除测试文件（*.test.js, *.spec.ts 等）
            test_patterns = ['*.test.js', '*.test.ts', '*.test.jsx', '*.test.tsx',
                           '*.spec.js', '*.spec.ts', '*.spec.jsx', '*.spec.tsx']
            
            for pattern in test_patterns:
                for test_file in self.project_path.rglob(pattern):
                    # 跳过 node_modules
                    if 'node_modules' not in str(test_file):
                        test_file.unlink()
                        removed_items.append(f"📄 {test_file.relative_to(self.project_path)}")
            
            if removed_items:
                print(f"🧹 已移除测试文件和配置:")
                # 只显示前5个，避免输出太长
                for item in removed_items[:5]:
                    print(f"   • {item}")
                if len(removed_items) > 5:
                    print(f"   • ... 还有 {len(removed_items) - 5} 项")
        
        except Exception as e:
            print(f"⚠️  移除测试文件失败: {str(e)}")
            # 不抛出异常，继续发布流程
    
    def _update_gitignore_for_tests(self):
        """更新 .gitignore 忽略测试文件"""
        try:
            gitignore_path = self.project_path / '.gitignore'
            
            # 读取现有内容
            existing_lines = set()
            if gitignore_path.exists():
                with open(gitignore_path, 'r', encoding='utf-8') as f:
                    existing_lines = set(line.strip() for line in f if line.strip() and not line.startswith('#'))
            
            # 测试相关的忽略规则
            test_patterns = [
                '# Test files and coverage',
                'test/',
                'tests/',
                '__tests__/',
                'spec/',
                'specs/',
                '*.test.js',
                '*.test.ts',
                '*.spec.js',
                '*.spec.ts',
                'coverage/',
                '.nyc_output/',
                '.coverage',
                'jest.config.*',
                'vitest.config.*',
            ]
            
            new_patterns = [p for p in test_patterns if p not in existing_lines and not p.startswith('#')]
            
            if new_patterns:
                with open(gitignore_path, 'a', encoding='utf-8') as f:
                    if existing_lines:  # 如果文件不是空的，先加个空行
                        f.write('\n')
                    f.write('\n# Test files and coverage\n')
                    for pattern in new_patterns:
                        if not pattern.startswith('#'):
                            f.write(pattern + '\n')
                
                print(f"📝 已更新 .gitignore（忽略测试文件）")
        
        except Exception as e:
            print(f"⚠️  更新 .gitignore 失败: {str(e)}")
            # 不抛出异常，继续发布流程
    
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
        print(f"")
        
        # 强制包含 .github 目录
        print(f"🔍 检查 workflow 文件...")
        workflow_dir = self.project_path / '.github' / 'workflows'
        if workflow_dir.exists():
            workflow_files = list(workflow_dir.glob('*.yml'))
            print(f"✓ 找到 {len(workflow_files)} 个 workflow 文件")
            for wf in workflow_files:
                print(f"  • {wf.name}")
        else:
            print(f"⚠️  警告: 未找到 .github/workflows 目录")
        
        print(f"")
        git_mgr.init_and_push(self.github_repo_url, push_tags=False)
        
        print(f"✅ 代码推送成功")
        
        # 验证 workflow 文件已推送
        workflow_file = self.project_path / '.github' / 'workflows'
        if workflow_file.exists():
            workflows = list(workflow_file.glob('*.yml'))
            if workflows:
                print(f"📝 已推送的 workflow 文件:")
                for wf in workflows:
                    print(f"   • {wf.name}")
        
        # 等待并验证 GitHub 处理 workflow 文件
        print(f"")
        print(f"⏳ 等待 GitHub 注册 workflow 文件...")
        print(f"💡 首次推送需要时间让 GitHub 识别 workflow")
        import time
        time.sleep(5)  # 等待5秒确保 GitHub 已处理 workflow 文件
        
        # 验证 workflow 是否可访问
        if self.github_repo_url:
            actions_url = f"{self.github_repo_url}/actions"
            print(f"")
            print(f"📊 查看 workflow 状态:")
            print(f"   {actions_url}")
            print(f"")
            print(f"✅ 如果 workflow 文件已被识别，应该能在 Actions 页面看到")
            print(f"   • 'Build and Publish to NPM' workflow")
            print(f"   • 如果没看到，请等待1-2分钟刷新页面")
        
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
            print(f"🚀 GitHub Actions 应该已自动触发")
            print(f"")
            print(f"💡 如果 workflow 没有自动运行:")
            print(f"   1. 访问仓库的 Actions 页面")
            print(f"   2. 选择对应的 workflow")
            print(f"   3. 点击 'Run workflow' 手动触发")
            print(f"")
            
            # 根据项目类型提供配置提示
            print(f"⚠️  重要：请先配置 GitHub Secrets")
            print(f"")
            
            if self.package_type == "python":
                print(f"📦 Python 项目需要配置 PyPI Token:")
                print(f"   1. 访问: https://pypi.org/manage/account/token/")
                print(f"   2. 创建 API Token")
                print(f"   3. 在 GitHub 仓库 Settings → Secrets 中添加:")
                print(f"      Name: PYPI_API_TOKEN")
                print(f"      Value: 您的 PyPI Token")
            elif self.package_type == "node.js":
                print(f"📦 Node.js 项目需要配置 NPM Token:")
                print(f"   1. 运行: npm login")
                print(f"   2. 创建: npm token create")
                print(f"   3. 在 GitHub 仓库 Settings → Secrets 中添加:")
                print(f"      Name: NPM_TOKEN")
                print(f"      Value: 您的 NPM Token")
            elif self.package_type == "docker":
                print(f"🐳 Docker 项目需要配置 Docker Hub Token:")
                print(f"   1. 访问: https://hub.docker.com/settings/security")
                print(f"   2. 创建 Access Token")
                print(f"   3. 在 GitHub 仓库 Settings → Secrets 中添加:")
                print(f"      Name: DOCKERHUB_USERNAME")
                print(f"      Name: DOCKERHUB_TOKEN")
            
            print(f"")
            print(f"📊 配置完成后，查看发布进度:")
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
    
    def _check_and_fix_npm_package(self):
        """检查并修复 NPM 包名和版本"""
        import json
        import requests
        
        package_json_path = self.project_path / "package.json"
        if not package_json_path.exists():
            print(f"⚠️  找不到 package.json 文件")
            return
        
        # 读取 package.json
        with open(package_json_path, 'r', encoding='utf-8') as f:
            package_data = json.load(f)
        
        original_name = package_data.get('name', '')
        original_version = package_data.get('version', '1.0.0')
        
        print(f"📦 原始包名: {original_name}")
        print(f"🏷️  原始版本: {original_version}")
        
        # 检查包名是否在 NPM 上存在
        try:
            response = requests.get(f"https://registry.npmjs.org/{original_name}", timeout=10)
            
            if response.status_code == 200:
                # 包已存在
                print(f"⚠️  包名 '{original_name}' 已在 NPM 上存在")
                
                # 检查是否已经有 bach- 前缀
                if not original_name.startswith('bach-'):
                    new_name = f"bach-{original_name}"
                    print(f"✨ 添加前缀: {new_name}")
                    
                    # 再次检查新包名
                    check_response = requests.get(f"https://registry.npmjs.org/{new_name}", timeout=10)
                    if check_response.status_code == 200:
                        print(f"ℹ️  包名 '{new_name}' 已存在，将检查版本号")
                        # 检查版本号冲突
                        npm_data = check_response.json()
                        existing_versions = list(npm_data.get('versions', {}).keys())
                        
                        if original_version in existing_versions:
                            # 版本号冲突，自动递增
                            new_version = self._increment_version(original_version)
                            print(f"⚠️  版本 {original_version} 已存在")
                            print(f"✨ 自动递增版本: {new_version}")
                            package_data['version'] = new_version
                            self.version = new_version
                        else:
                            print(f"✅ 版本 {original_version} 可用")
                    else:
                        print(f"✅ 新包名 '{new_name}' 可用")
                    
                    package_data['name'] = new_name
                    self.package_name = new_name
                    
                    # 保存修改
                    with open(package_json_path, 'w', encoding='utf-8') as f:
                        json.dump(package_data, f, indent=2, ensure_ascii=False)
                    
                    print(f"✅ 已更新 package.json")
                else:
                    # 已有前缀，只检查版本
                    npm_data = response.json()
                    existing_versions = list(npm_data.get('versions', {}).keys())
                    
                    if original_version in existing_versions:
                        new_version = self._increment_version(original_version)
                        print(f"⚠️  版本 {original_version} 已存在")
                        print(f"✨ 自动递增版本: {new_version}")
                        package_data['version'] = new_version
                        self.version = new_version
                        
                        with open(package_json_path, 'w', encoding='utf-8') as f:
                            json.dump(package_data, f, indent=2, ensure_ascii=False)
                        
                        print(f"✅ 已更新 package.json")
                    else:
                        print(f"✅ 版本 {original_version} 可用")
            else:
                # 包不存在，可以使用
                print(f"✅ 包名 '{original_name}' 可用")
                
        except requests.RequestException as e:
            print(f"⚠️  无法连接到 NPM 仓库: {str(e)}")
            print(f"ℹ️  将使用原始包名和版本继续")
    
    def _increment_version(self, version: str) -> str:
        """自动递增版本号"""
        parts = version.split('.')
        if len(parts) != 3:
            # 版本号格式不正确，返回默认递增
            return f"{version}.1"
        
        try:
            major, minor, patch = map(int, parts)
            # 递增 patch 版本
            return f"{major}.{minor}.{patch + 1}"
        except ValueError:
            # 无法解析，返回默认递增
            return f"{version}.1"
    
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
