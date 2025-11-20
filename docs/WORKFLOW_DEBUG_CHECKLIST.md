# GitHub Actions Workflow 调试清单

## 🎯 问题：Workflow 不自动执行

如果您的 NPM/PyPI 发布 workflow 没有自动运行，请按照以下清单逐一检查。

## ✅ 检查清单

### 1. Workflow 文件是否存在？

**检查本地：**
```bash
ls -la .github/workflows/
```

**应该看到：**
```
npm-publish.yml     (Node.js 项目)
pypi-publish.yml    (Python 项目)
docker-publish.yml  (Docker 项目)
```

**如果没有：**
- ❌ workflow 文件没有生成
- 💡 检查 RepoFlow 日志，看步骤 3 是否成功

---

### 2. Workflow 文件是否被提交？

**检查最近一次提交：**
```bash
git log -1 --stat
```

**应该包含：**
```
.github/workflows/npm-publish.yml | 42 ++++++++
```

**如果没有：**
```bash
# 手动添加并提交
git add .github/workflows/
git commit -m "Add workflow"
git push
```

---

### 3. Workflow 文件是否被推送到 GitHub？

**访问 GitHub 仓库：**
```
https://github.com/your-org/your-repo/tree/main/.github/workflows
```

**应该看到：**
- npm-publish.yml 文件

**如果没有：**
```bash
# 手动推送
git push origin main
```

---

### 4. GitHub Actions 是否启用？

**访问：**
```
https://github.com/your-org/your-repo/actions
```

**检查：**
- ✅ 能否看到 Actions 页面？
- ✅ 是否显示 "Workflows" 列表？
- ✅ 能否看到 "Build and Publish to NPM" workflow？

**如果禁用：**
1. 进入 Settings → Actions → General
2. 选择 "Allow all actions and reusable workflows"
3. 点击 Save

---

### 5. Tag 是否正确推送？

**检查远程 tags：**
```bash
git ls-remote --tags origin
```

**应该看到：**
```
abc123def...    refs/tags/v1.0.0
```

**如果没有：**
```bash
# 创建并推送 tag
git tag v1.0.0
git push origin v1.0.0
```

---

### 6. Tag 格式是否正确？

Workflow 触发条件是：
```yaml
on:
  push:
    tags:
      - 'v*'
```

**正确的 tag 格式：**
- ✅ `v1.0.0`
- ✅ `v2.1.3`
- ✅ `v0.0.1`

**错误的 tag 格式：**
- ❌ `1.0.0` (缺少 v 前缀)
- ❌ `release-1.0.0`
- ❌ `version1.0.0`

---

### 7. Secrets 是否配置？

**NPM 项目需要：**
```
Name: NPM_TOKEN
Value: npm_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**检查：**
1. Settings → Secrets and variables → Actions
2. 查看 Repository secrets
3. 确认 `NPM_TOKEN` 存在

**如果没有：**
```bash
# 生成 NPM Token
npm login
npm token create

# 然后在 GitHub 添加 Secret
```

---

### 8. Workflow 运行历史

**访问：**
```
https://github.com/your-org/your-repo/actions
```

**检查：**
- 是否有运行记录？
- 最近一次运行是什么时候？
- 运行状态是什么？（成功/失败/进行中）

**如果有失败记录：**
- 点击查看日志
- 查找错误信息
- 根据错误修复

---

### 9. 手动触发测试

如果自动触发不工作，先尝试手动触发：

1. 访问 Actions 页面
2. 选择对应的 workflow
3. 点击 "Run workflow" 下拉菜单
4. 选择分支 (main)
5. 点击绿色的 "Run workflow" 按钮

**如果手动触发成功：**
- 说明 workflow 文件没问题
- 说明 secrets 配置正确
- 问题在于自动触发机制

---

### 10. RepoFlow 日志检查

查看 RepoFlow 执行时的输出：

**步骤 3: 生成 Pipeline**
```
✓ workflow 文件已创建: .github/workflows/npm-publish.yml
✓ 文件大小: 1024 bytes
```

**步骤 4: 推送代码**
```
✓ 找到 1 个 workflow 文件
  • npm-publish.yml
✓ 已添加 .github 目录
✓ 已创建提交: abc1234
✓ 提交包含 workflow 文件:
  • .github/workflows/npm-publish.yml
```

**步骤 5: 触发发布**
```
✓ 推送 tag: v1.0.0
✓ 推送状态: ...
✓ Tag 已推送到远程仓库
```

**如果没有看到这些信息：**
- workflow 文件可能没有被创建
- 或者没有被正确提交和推送

---

## 🔧 常见问题及解决方案

### 问题 1: Workflow 文件不在仓库中

**症状：**
- GitHub 上看不到 .github/workflows/ 目录
- Actions 页面空白

**解决：**
```bash
# 手动推送 workflow 文件
cd your-project
git add .github/workflows/
git commit -m "Add GitHub Actions workflow"
git push origin main
```

---

### 问题 2: Tag 推送了但 Workflow 没触发

**症状：**
- Tag 存在于仓库
- Workflow 文件存在
- 但 Actions 页面没有运行记录

**原因：**
- GitHub 可能还没有注册 workflow

**解决：**
```bash
# 等待 1-2 分钟后，删除 tag 并重新创建
git tag -d v1.0.0
git push origin :refs/tags/v1.0.0

# 等待一会儿
sleep 10

# 重新创建并推送
git tag v1.0.0
git push origin v1.0.0
```

---

### 问题 3: 首次推送 Workflow 未被识别

**症状：**
- 这是新仓库的第一次 workflow
- Workflow 和 tag 同时推送

**原因：**
- GitHub 处理 workflow 需要时间

**解决方案 1（推荐）：**
```bash
# 1. 先推送代码（包括 workflow）
git push origin main

# 2. 等待 1-2 分钟

# 3. 再推送 tag
git tag v1.0.0
git push origin v1.0.0
```

**解决方案 2（手动触发）：**
1. 推送代码后，访问 Actions 页面
2. 等待看到 workflow 出现
3. 然后再推送 tag，或手动触发

---

### 问题 4: Actions 权限不足

**症状：**
```
Error: Resource not accessible by integration
```

**解决：**
1. Settings → Actions → General
2. "Workflow permissions" 设置为：
   - ✅ Read and write permissions
3. 勾选 "Allow GitHub Actions to create and approve pull requests"
4. 保存

---

### 问题 5: Workflow 文件语法错误

**症状：**
- Workflow 不出现在列表中
- GitHub 没有错误提示

**检查：**
```bash
# 使用 yamllint 检查语法
pip install yamllint
yamllint .github/workflows/npm-publish.yml
```

**或在线检查：**
- https://www.yamllint.com/

---

## 🚀 最佳实践

### 推荐的发布流程

**第一次发布新仓库：**
```bash
1. 使用 RepoFlow 创建仓库并推送代码
2. 等待 1-2 分钟
3. 访问 GitHub Actions 页面，确认 workflow 已注册
4. 使用 RepoFlow 触发发布（推送 tag）
```

**后续发布：**
```bash
1. 直接使用 RepoFlow 发布
2. 或手动推送 tag 触发
```

### RepoFlow 自动化流程

RepoFlow 现在会：
```
✅ 步骤 3: 生成 workflow + 验证文件创建
✅ 步骤 4: 推送代码 + 验证文件在提交中 + 等待5秒
✅ 步骤 5: 推送 tag + 显示推送状态
```

---

## 📊 验证 Workflow 是否工作

### 立即检查
推送 tag 后，立即访问：
```
https://github.com/your-org/your-repo/actions
```

应该能看到：
- 🟡 正在运行的 workflow (黄色圆圈)
- 或者 ✅ 已完成的 workflow (绿色勾)
- 或者 ❌ 失败的 workflow (红色叉)

### 1 分钟后检查
如果立即没看到，等待 1 分钟后刷新页面。

### 5 分钟后仍然没有
如果 5 分钟后仍然没有运行记录：
1. ❌ Workflow 确实没有被触发
2. 按照本清单重新检查所有项目

---

## 🆘 紧急解决方案

如果以上都无效，使用手动发布：

**NPM：**
```bash
cd your-project
npm publish --access public
```

**PyPI：**
```bash
cd your-project
python -m build
twine upload dist/*
```

**Docker：**
```bash
docker build -t your-image .
docker push your-image
```

---

## 📞 获取帮助

如果问题仍然存在：

1. 收集信息：
   - RepoFlow 完整日志
   - GitHub Actions 截图
   - 错误信息

2. 检查文档：
   - `docs/GITHUB_ACTIONS_TROUBLESHOOT.md`
   - `docs/NPM_AUTO_FIX.md`

3. 查看 GitHub 文档：
   - https://docs.github.com/en/actions

---

**最后更新**: 2025-11-20  
**版本**: v2.0+

