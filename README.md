# RepoFlow - 代码包自动发布工具

一键发布 Python、Node.js、Docker 项目到 GitHub 和对应的包管理平台。

## ✨ 核心功能

- **GitHub 仓库创建** - 自动创建 GitHub 仓库（支持组织和个人账户）
- **PyPI 包发布** - 自动发布 Python 包到 PyPI
- **NPM 包发布** - 自动发布 Node.js 包到 NPM
- **Docker 镜像发布** - 自动发布 Docker 镜像到 Docker Hub
- **CI/CD 自动化** - 自动生成 GitHub Actions 工作流
- **敏感信息扫描** - 防止意外泄露 Token 和密钥

## 🚀 快速开始

### 安装

```bash
# 克隆项目
git clone https://github.com/your-org/RepoFlow.git
cd RepoFlow

# 安装依赖
pip install -r requirements.txt
```

### 使用

#### 方式 1: 图形界面（推荐）

```bash
# 启动 GUI
./run-mcp-factory.sh   # macOS/Linux
# 或
./run-mcp-factory.bat  # Windows
```

#### 方式 2: 命令行

```bash
python repoflow.py publish \
  --project-path /path/to/your/project \
  --repo-name my-awesome-package \
  --version 1.0.0
```

## 📋 使用流程

1. **配置 GitHub Token**
   - 点击 "设置" 按钮
   - 输入 GitHub Personal Access Token
   - 所需权限：`repo`, `workflow`, `write:packages`

2. **选择项目**
   - 点击 "📁 选择项目" 按钮
   - 选择您的项目文件夹
   - 工具会自动检测项目类型

3. **填写信息**
   - 仓库名称：GitHub 仓库名
   - 版本号：包版本号（如 1.0.0）
   - 组织名称：（可选）发布到组织账户

4. **开始发布**
   - 点击 "🚀 开始发布" 按钮
   - 等待自动完成以下步骤：
     - ✅ 扫描敏感信息
     - ✅ 创建 GitHub 仓库
     - ✅ 生成 CI/CD 工作流
     - ✅ 推送代码到 GitHub
     - ✅ 触发自动发布

## 🔧 支持的项目类型

### Python 项目
- 需要包含 `setup.py` 或 `pyproject.toml`
- 自动发布到 PyPI
- 使用 `twine` 上传

### Node.js 项目
- 需要包含 `package.json`
- 自动发布到 NPM
- 使用 `npm publish` 上传

### Docker 项目
- 需要包含 `Dockerfile`
- 自动发布到 Docker Hub
- 使用 `docker push` 上传

## ⚙️ 配置说明

### GitHub Token

1. 访问：https://github.com/settings/tokens/new
2. 创建新的 Personal Access Token
3. 勾选以下权限：
   - ✅ `repo` - 完整仓库访问
   - ✅ `workflow` - 工作流管理
   - ✅ `write:packages` - 包发布权限
4. 生成 Token 并保存到设置中

### PyPI Token（Python 项目）

1. 访问：https://pypi.org/manage/account/token/
2. 创建 API Token
3. 在 GitHub 仓库中添加 Secret：
   - Name: `PYPI_API_TOKEN`
   - Value: 您的 PyPI Token

### NPM Token（Node.js 项目）

1. 运行：`npm login`
2. 创建 Token：`npm token create`
3. 在 GitHub 仓库中添加 Secret：
   - Name: `NPM_TOKEN`
   - Value: 您的 NPM Token

### Docker Hub Token（Docker 项目）

1. 访问：https://hub.docker.com/settings/security
2. 创建 Access Token
3. 在 GitHub 仓库中添加 Secrets：
   - Name: `DOCKERHUB_USERNAME`
   - Value: Docker Hub 用户名
   - Name: `DOCKERHUB_TOKEN`
   - Value: Docker Hub Token

## 📁 项目结构

```
RepoFlow/
├── src/                    # 核心源代码
│   ├── github_manager.py   # GitHub 仓库管理
│   ├── git_manager.py      # Git 操作
│   ├── pipeline_generator.py  # CI/CD 生成
│   ├── secret_scanner.py   # 敏感信息扫描
│   ├── project_detector.py # 项目类型检测
│   └── workflow_executor.py   # 工作流执行
├── templates/              # CI/CD 模板
│   ├── pypi-publish.yml    # PyPI 发布工作流
│   ├── npm-publish.yml     # NPM 发布工作流
│   └── docker-publish.yml  # Docker 发布工作流
├── mcp_factory_gui.py      # 图形界面
├── repoflow.py             # 命令行工具
└── requirements.txt        # 项目依赖

## 🛠️ 开发

### 运行测试

```bash
python -m pytest tests/
```

### 构建可执行文件

```bash
python build_exe.py
```

## 📝 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📮 联系方式

- Issues: https://github.com/your-org/RepoFlow/issues
- Email: your-email@example.com

---

**注意**: 请妥善保管您的 GitHub Token 和其他 API Token，不要泄露给他人。
