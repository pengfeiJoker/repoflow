# GitHub Actions Workflow 故障排查指南

## 📋 问题：Workflow 没有自动运行

如果您的 NPM/PyPI/Docker 发布 workflow 没有自动运行，请按以下步骤排查：

## 🔍 1. 检查 Workflow 文件是否存在

Workflow 文件必须在正确的位置：

```
your-project/
└── .github/
    └── workflows/
        ├── npm-publish.yml     (Node.js 项目)
        ├── pypi-publish.yml    (Python 项目)
        └── docker-publish.yml  (Docker 项目)
```

**检查命令：**
```bash
ls -la .github/workflows/
```

**预期输出：**
```
-rw-r--r-- npm-publish.yml
```

## 🏷️ 2. 检查 Tag 是否正确推送

Workflow 是通过 **创建 tag** 触发的，不是通过普通 commit。

**检查本地 tags：**
```bash
git tag
```

**检查远程 tags：**
```bash
git ls-remote --tags origin
```

**预期输出：**
```
refs/tags/v1.0.0
refs/tags/v1.0.1
```

**如果没有 tag，创建并推送：**
```bash
git tag v1.0.0
git push origin v1.0.0
```

## ⚙️ 3. 检查 GitHub Actions 是否启用

### 方法一：通过 GitHub 网页
1. 打开您的 GitHub 仓库
2. 点击 `Actions` 标签
3. 如果看到 "Workflows disabled"，点击 `I understand...` 启用

### 方法二：检查仓库设置
1. 进入 `Settings` → `Actions` → `General`
2. 确保 "Actions permissions" 设置为：
   - ✅ `Allow all actions and reusable workflows`
   - 或 `Allow [organization] actions and reusable workflows`

## 🔐 4. 检查 Secrets 是否配置

Workflow 需要相应的 secrets 才能发布包。

### NPM 项目需要：
```
NPM_TOKEN
```

### Python 项目需要：
```
PYPI_API_TOKEN
```

### Docker 项目需要：
```
DOCKERHUB_USERNAME
DOCKERHUB_TOKEN
```

**检查步骤：**
1. 进入 `Settings` → `Secrets and variables` → `Actions`
2. 确认相应的 secret 已添加
3. Secret 名称必须完全匹配（区分大小写）

## 🐛 5. 检查 Workflow 运行日志

如果 workflow 已运行但失败了：

1. 打开 `Actions` 标签
2. 找到对应的 workflow run
3. 点击查看详细日志
4. 查找错误信息

### 常见错误及解决方案

#### 错误 1：`npm ERR! need auth`
```
Error: npm ERR! need auth This command requires you to be logged in.
```

**原因**：`NPM_TOKEN` 未配置或配置错误

**解决**：
1. 确认 `NPM_TOKEN` 在 GitHub Secrets 中
2. 确认 token 名称大小写正确
3. 重新生成 NPM token 并更新

#### 错误 2：`403 Forbidden`
```
Error: 403 Forbidden - PUT https://registry.npmjs.org/your-package
```

**原因**：
- 包名已被占用
- 没有发布权限
- Token 权限不足

**解决**：
1. 检查包名是否可用
2. 确认 NPM token 有 `automation` 权限
3. 使用 `bach-` 前缀避免冲突（RepoFlow 会自动处理）

#### 错误 3：`npm ERR! 404 Not Found`
```
Error: npm ERR! 404 Not Found - GET https://registry.npmjs.org/your-package
```

**原因**：首次发布，包不存在（这是正常的）

**解决**：确保 `npm publish --access public` 正确执行

#### 错误 4：版本号冲突
```
Error: npm ERR! You cannot publish over the previously published versions
```

**原因**：版本号已发布

**解决**：
1. 更新 `package.json` 中的版本号
2. 创建新的 tag：`git tag v1.0.1 && git push origin v1.0.1`

#### 错误 5：`npm ci` 失败
```
Error: npm ci can only install packages when your package.json and package-lock.json are in sync
```

**原因**：`package-lock.json` 不同步

**解决**：
```bash
rm package-lock.json
npm install
git add package-lock.json
git commit -m "Update package-lock.json"
git push
```

## 📊 6. 手动触发 Workflow

如果自动触发不工作，可以手动触发：

1. 进入 `Actions` 标签
2. 选择对应的 workflow（如 "Build and Publish to NPM"）
3. 点击 `Run workflow` 下拉菜单
4. 选择分支
5. 点击 `Run workflow` 按钮

## ✅ 7. 完整的发布检查清单

在创建 tag 之前，确认：

- [ ] `.github/workflows/` 目录存在
- [ ] workflow 文件（`npm-publish.yml`）存在
- [ ] `package.json` 配置正确
- [ ] GitHub Actions 已启用
- [ ] Secrets 已配置（`NPM_TOKEN`）
- [ ] 包名可用或使用了 `bach-` 前缀
- [ ] 版本号未被占用

## 🚀 8. 正确的发布流程

RepoFlow 自动化流程：

```bash
# 1. RepoFlow 自动生成 workflow 文件
./run-mcp-factory.sh

# 2. 选择项目并填写信息
# 3. 点击"开始发布"

# RepoFlow 会自动：
# ✅ 检查包名冲突（自动添加 bach- 前缀）
# ✅ 检查版本号冲突（自动递增版本）
# ✅ 生成 workflow 文件
# ✅ 推送代码到 GitHub
# ✅ 创建 tag 触发 workflow
```

**发布后：**
1. 访问 GitHub 仓库的 `Actions` 页面
2. 查看 workflow 运行状态
3. 等待 2-5 分钟完成发布

## 🔄 9. 重新发布

如果需要重新发布：

```bash
# 1. 更新代码
git add .
git commit -m "Update code"
git push

# 2. 创建新版本 tag
git tag v1.0.1
git push origin v1.0.1

# 3. Workflow 会自动运行
```

## 📝 10. 查看发布结果

**NPM 包：**
```bash
npm view your-package-name
```

**或访问：**
```
https://www.npmjs.com/package/your-package-name
```

**PyPI 包：**
```
https://pypi.org/project/your-package-name/
```

**Docker 镜像：**
```
https://hub.docker.com/r/username/image-name
```

## 💡 11. 最佳实践

1. **在本地测试**
   ```bash
   npm run build  # 确保能构建成功
   npm test       # 确保测试通过
   ```

2. **检查 package.json**
   ```json
   {
     "name": "your-package",
     "version": "1.0.0",
     "main": "index.js",
     "files": [
       "dist",
       "lib",
       "README.md"
     ]
   }
   ```

3. **使用语义化版本**
   - `1.0.0` → 首次发布
   - `1.0.1` → Bug 修复
   - `1.1.0` → 新功能
   - `2.0.0` → 破坏性更改

4. **添加 README**
   - 包含使用说明
   - 包含安装命令
   - 包含示例代码

## ❓ 12. 仍然无法解决？

如果以上步骤都无法解决问题：

1. **检查 GitHub 状态**
   - 访问：https://www.githubstatus.com/
   - 确认 Actions 服务正常

2. **查看 RepoFlow 日志**
   - 检查终端输出
   - 查找错误信息

3. **联系支持**
   - 提供 workflow 日志
   - 提供错误截图
   - 说明已尝试的步骤

---

**提示**：RepoFlow 会自动处理大多数常见问题，如包名冲突和版本号递增。确保按照提示配置 GitHub Secrets 即可。

