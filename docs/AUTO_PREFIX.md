# Bach- 前缀自动添加功能

## 📋 功能说明

RepoFlow 会自动为所有仓库和包添加 `bach-` 前缀，统一命名规范。

## 🎯 自动添加前缀的内容

### 1. GitHub 仓库名

**输入**：
```
仓库名称: my-awesome-app
```

**自动处理**：
```
📝 原仓库名: my-awesome-app
✨ 新仓库名: bach-my-awesome-app (自动添加前缀)
```

**结果**：
- GitHub 仓库：`https://github.com/your-org/bach-my-awesome-app`
- 仓库 URL：`bach-my-awesome-app.git`

### 2. NPM 包名 (Node.js 项目)

**原 package.json**：
```json
{
  "name": "express-utils",
  "version": "1.0.0"
}
```

**自动修改后**：
```json
{
  "name": "bach-express-utils",
  "version": "1.0.0"
}
```

**发布到 NPM**：
```bash
npm install bach-express-utils
```

### 3. PyPI 包名 (Python 项目)

**原 setup.py**：
```python
setup(
    name="data-analyzer",
    version="1.0.0",
)
```

**自动修改后**：
```python
setup(
    name="bach-data-analyzer",
    version="1.0.0",
)
```

**发布到 PyPI**：
```bash
pip install bach-data-analyzer
```

**原 pyproject.toml**：
```toml
[project]
name = "my-tool"
version = "1.0.0"
```

**自动修改后**：
```toml
[project]
name = "bach-my-tool"
version = "1.0.0"
```

## 🔄 完整执行流程

### GUI 输入
```
📁 项目文件夹: /path/to/my-project
📦 仓库名称: awesome-tool
🏷️ 版本号: 1.0.0
```

### 步骤 1: 设置项目信息
```
📝 原仓库名: awesome-tool
✨ 新仓库名: bach-awesome-tool (自动添加前缀)
```

### 步骤 2: 创建仓库
```
🔗 组织: your-org
📦 仓库: bach-awesome-tool
📝 创建仓库...
✅ 仓库创建成功
🔗 仓库地址: https://github.com/your-org/bach-awesome-tool
```

### 步骤 3: 生成 Pipeline
```
🔍 项目类型: node.js
📦 原包名: awesome-tool
✨ 新包名: bach-awesome-tool (自动添加前缀)
✅ 已更新 package.json 中的包名
```

### 步骤 3.5: 检查版本号
```
📦 包名: bach-awesome-tool
🏷️ 当前版本: 1.0.0
🔍 检查 NPM 仓库...
✅ 包名 'bach-awesome-tool' 可用（首次发布）
✅ 版本号 1.0.0 可用
```

### 最终结果
- ✅ GitHub 仓库：`bach-awesome-tool`
- ✅ NPM 包名：`bach-awesome-tool`
- ✅ 配置文件已更新

## 💡 智能处理

### 避免重复添加

如果输入的名称已经包含 `bach-` 前缀：

**输入**：
```
仓库名称: bach-my-app
```

**处理**：
```
📝 仓库名: bach-my-app (已有前缀)
```

**结果**：不会变成 `bach-bach-my-app`

### 多场景适配

#### 场景 1: 仓库名和包名一致
```
输入仓库名: my-tool
→ GitHub 仓库: bach-my-tool
→ package.json: "name": "bach-my-tool"
```

#### 场景 2: 包名在配置文件中不同
```
输入仓库名: my-app
package.json 中: "name": "custom-package"

→ GitHub 仓库: bach-my-app
→ package.json: "name": "bach-custom-package"
```

#### 场景 3: 作用域包 (NPM)
```
package.json 中: "name": "@myorg/package"
→ 处理后: "name": "bach-@myorg/package"
```

## 📝 手动指定名称

如果您想使用不带前缀的原始名称，可以：

### 方法 1: 在输入时就添加 bach-
```
仓库名称: bach-my-app
```
RepoFlow 会识别已有前缀，不会重复添加。

### 方法 2: 发布后手动修改（不推荐）

发布完成后，您可以在 GitHub 上修改仓库名称，但这会导致：
- 包名和仓库名不一致
- 后续更新需要手动处理

## ⚙️ 修改的文件

### Node.js 项目
- ✅ `package.json` - 自动更新 `name` 字段

### Python 项目
- ✅ `setup.py` - 自动更新 `name=` 参数
- ✅ `pyproject.toml` - 自动更新 `name =` 字段

### Docker 项目
- ℹ️ Docker 镜像名通常在 workflow 中定义，无需修改配置文件

## 🔍 验证前缀

### 检查仓库
```bash
# 查看远程仓库
git remote -v
# 应该显示: origin  https://github.com/org/bach-xxx.git
```

### 检查 NPM 包
```bash
# 查看 package.json
cat package.json | grep "name"
# 应该显示: "name": "bach-xxx"
```

### 检查 PyPI 包
```bash
# 查看 setup.py
cat setup.py | grep "name="
# 应该显示: name="bach-xxx"

# 或查看 pyproject.toml
cat pyproject.toml | grep "name ="
# 应该显示: name = "bach-xxx"
```

## ✅ 优势

1. **统一命名**：所有包都有统一的前缀
2. **避免冲突**：减少与现有包的命名冲突
3. **品牌识别**：一眼就能识别出是 bach 系列的包
4. **自动化**：无需手动修改配置文件
5. **智能处理**：避免重复添加前缀

## 🚀 使用示例

### 发布 Node.js 包

**步骤**：
1. 准备项目（package.json 中 name 可以是任意名称）
2. 运行 RepoFlow
3. 输入仓库名（不需要带 bach- 前缀）
4. 点击"开始发布"

**结果**：
```
GitHub: https://github.com/org/bach-my-package
NPM: npm install bach-my-package
```

### 发布 Python 包

**步骤**：
1. 准备项目（setup.py 或 pyproject.toml 中 name 可以是任意名称）
2. 运行 RepoFlow
3. 输入仓库名（不需要带 bach- 前缀）
4. 点击"开始发布"

**结果**：
```
GitHub: https://github.com/org/bach-my-tool
PyPI: pip install bach-my-tool
```

## 📊 前后对比

### 之前（无前缀）
```
输入: my-app
GitHub: my-app
NPM: my-app
问题: 
  ❌ 容易与其他包冲突
  ❌ 没有品牌标识
  ❌ 需要手动避免冲突
```

### 现在（自动前缀）
```
输入: my-app
GitHub: bach-my-app
NPM: bach-my-app
优势:
  ✅ 统一命名规范
  ✅ 减少命名冲突
  ✅ 品牌识别度高
  ✅ 完全自动化
```

## ❓ 常见问题

### Q: 如果我不想要前缀怎么办？
A: 目前前缀是强制添加的，以保证统一的命名规范。如果真的需要去掉，可以在发布后手动修改配置文件并重新发布。

### Q: 前缀会影响 import 吗？
A: 
- **Node.js**: 使用 `import ... from 'bach-my-package'` 或 `require('bach-my-package')`
- **Python**: 使用 `import bach_my_package` 或 `from bach_my_package import ...`

### Q: 我的包已经发布了，想添加前缀怎么办？
A: 需要以新包名重新发布。旧包名的包仍然会保留在 NPM/PyPI 上。

### Q: 可以自定义前缀吗？
A: 目前固定为 `bach-`，如需自定义请联系开发团队。

---

**提示**：所有前缀添加都是自动的，您只需要专注于开发，其余的交给 RepoFlow！🚀

