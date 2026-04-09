# Resume Optimizer

一个本地运行的简历优化生成器 MVP。输入岗位 JD、原始经历和技能标签，页面会输出：

- 面向目标岗位的职业概述
- ATS 关键词提取
- 更适合写进简历的经历表达
- 可直接复制的 Markdown 简历草稿

这个版本只依赖 Python 标准库，适合你先做项目展示、放到 GitHub，再继续接入大模型或导出 PDF。

## 项目结构

```text
.
├── main.py
├── resume_optimizer
│   ├── engine.py
│   └── server.py
├── static
│   ├── app.js
│   ├── index.html
│   └── styles.css
└── tests
    └── test_engine.py
```

## 本地运行

```bash
python3 main.py
```

打开 `http://127.0.0.1:8000`

## 运行测试

```bash
python3 -m unittest discover -s tests
```

## 后续可以继续加的方向

- 接入 OpenAI / 本地模型，做更强的 JD 匹配和改写
- 增加“导出 PDF / DOCX”
- 增加多模板简历样式
- 增加用户登录和历史记录
- 部署到 Render、Railway 或 Vercel（前后端拆分后）

## 上传到 GitHub

如果你当前目录还没初始化 Git，可以直接执行：

```bash
git init
git add .
git commit -m "feat: init resume optimizer project"
git branch -M main
git remote add origin <你的仓库地址>
git push -u origin main
```

## 注意

- 当前工具是“表达优化器”，不是事实生成器。
- 不要把不存在的项目结果、营收数字、团队规模写进简历。
- 如果要拿来真实投递，建议你逐条核对输出内容。
