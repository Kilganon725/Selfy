# Selfy

![Selfy preview](assets/selfy-preview.svg)

Selfy 是一个面向求职场景的简历优化生成器。你输入岗位 JD、个人经历和技能标签，它会输出更适合投递的职业概述、ATS 关键词、优化后的经历表述，以及可直接复制的 Markdown 简历草稿。

当前版本已经支持两种模式：

- `规则模式`：零配置、本地直接运行、无外部依赖
- `AI 模式`：接入 OpenAI Responses API，生成更自然的岗位定制化内容

## 为什么这个项目适合放 GitHub

- 方向清晰：求职工具，需求场景明确
- 易于演示：启动后就是完整网页，不是只停留在脚本层
- 容易继续扩展：可以继续接 PDF 导出、账号系统、历史记录、多模板
- 技术表达完整：前端、后端、规则引擎、可选 AI 集成都有

## 功能

- 粘贴目标岗位 JD，自动抽取关键词
- 根据经历和技能生成职业概述
- 改写经历文案，突出结果、执行路径和岗位相关性
- 输出 Markdown 简历，方便继续加工
- AI 模式失败时自动回退到规则模式，不会直接报废

## 技术栈

- Python 3 标准库
- `http.server` 本地 Web 服务
- 原生 HTML / CSS / JavaScript
- OpenAI Responses API（可选）

## 快速开始

### 1. 本地运行

```bash
python3 main.py
```

打开 `http://127.0.0.1:8000`

### 2. 启用 AI 模式

先在终端配置环境变量：

```bash
export OPENAI_API_KEY="<your_api_key>"
export OPENAI_MODEL="gpt-5-mini"
python3 main.py
```

页面里切换到 `AI 模式` 即可。如果 `OPENAI_API_KEY` 不存在，服务端会自动回退到规则模式，并在页面提示原因。

## 测试

```bash
python3 -m unittest discover -s tests
```

## 项目结构

```text
.
├── assets
│   └── selfy-preview.svg
├── main.py
├── resume_optimizer
│   ├── ai.py
│   ├── engine.py
│   └── server.py
├── static
│   ├── app.js
│   ├── index.html
│   └── styles.css
└── tests
    ├── test_ai.py
    └── test_engine.py
```

## 工作流

```text
1. 输入岗位 JD + 原始经历 + 技能
2. 选择规则模式或 AI 模式
3. 后端整理输入并生成结构化结果
4. 前端展示职业概述 / 关键词 / 经历优化 / Markdown 简历
```

## 适合继续扩展的方向

- 导出 PDF / DOCX 简历
- 增加多种视觉模板
- 增加岗位匹配评分
- 增加用户登录与历史记录
- 接入数据库和云端部署
- 增加中英双语简历输出

## 责任边界

- 这是一个“简历表达优化器”，不是“事实生成器”
- 不应该伪造收入、团队规模、业绩数据、项目归属
- AI 输出在真实投递前仍然需要人工逐条核对

## OpenAI API 说明

这个版本的 AI 模式基于 OpenAI 官方推荐的 Responses API 和 Structured Outputs 设计：

- Responses API：<https://platform.openai.com/docs/guides/migrate-to-responses>
- Models：<https://platform.openai.com/docs/models>
- API Reference：<https://platform.openai.com/docs/api-reference/responses/compact?api-mode=responses>
