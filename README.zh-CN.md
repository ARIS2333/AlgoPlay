# Structura

[English](README.md) | **简体中文**

## 项目简介

Structura 是一个面向本科数据结构与算法教学的研究原型，能够将编程题目转化为可交互的算法可视化。

学生输入题目并生成可视化后，可以修改输入数据、逐步观察算法执行过程。工具旨在帮助学生理解数据结构和算法的行为，进而独立实现自己的解法，而不直接展示参考解法代码。

### 主要功能

- **针对题目生成可视化：** LLM 根据提交的题目生成算法与绘图代码，而非从预设动画中选择。
- **自定义输入：** 通过带有字段说明的输入控件，尝试不同的数组、树、图等数据。
- **手动探索：** 前进一步、后退一步、从头开始，或跳转到指定步骤。
- **灵活的视觉表达：** 生成的 HTML、SVG 或 Canvas 可以按需组合数据结构、指针、高亮和中间状态。
- **示例题库：** 提供七道入门示例，覆盖链表、栈、树、堆、排序、图和动态规划。
- **生成检查与修复：** 后端核对可识别的题目样例答案，并在浏览器中运行生成的画面后再返回结果。
- **模型服务切换：** 通过各自的 Python SDK 调用 OpenAI 或 Qwen。

生成提示词覆盖本科常见数据结构与算法技巧，包括递归、回溯、哈希和并查集。这些范围不是固定白名单，学生也可以尝试其他题目。具体支持程度和正确性取决于生成的模块，不能保证每道 LeetCode 题目都正确运行。

## 本地开发与启动

### 环境要求

- Python 3.11 或以上版本
- Node.js 20 或以上版本，以及 npm
- OpenAI 或 DashScope 的 API Key 与对应模型访问权限

### 1. 配置并启动后端

在项目根目录执行：

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

Windows 环境使用 `.venv\Scripts\activate` 激活虚拟环境。

首次配置时，复制环境变量模板：

```sh
cp .env.example .env
```

如果已经存在 `backend/.env`，请直接编辑，不要覆盖。选择一组模型服务配置，并填写 API Key 和模型名称。

**OpenAI 配置：**

```dotenv
PROVIDER=openai
API_KEY=your-openai-key
BASE_URL=https://api.openai.com/v1
MODEL=your-model-name
REASONING_EFFORT=low
```

OpenAI 适配器使用 Responses API。所选模型需要支持配置中的推理强度和 JSON 输出。

**DashScope 配置：**

```dotenv
PROVIDER=dashscope
API_KEY=your-dashscope-key
BASE_URL=https://your-workspace.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
MODEL=your-model-name
```

请使用你的账号实际可用的服务地址和模型。DashScope 适配器会将兼容模式地址转换为同一主机上的原生 SDK 地址。只保留一组配置生效，将另一组注释掉。密钥仅保存在后端，`.env` 已被 Git 忽略。

在 `backend/` 目录、虚拟环境已激活的情况下启动后端：

```sh
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

修改 `.env` 后需要重启后端。

### 2. 启动前端

打开第二个终端，在项目根目录执行：

```sh
cd frontend
npm ci
npm run dev
```

访问 [http://127.0.0.1:5173](http://127.0.0.1:5173)。前端开发服务器会将 API 请求转发到运行在 8000 端口的后端。

输入题目，或从示例题库中选择题目，然后点击 **Generate visualization（生成可视化）**。生成后，修改输入并点击 **Apply input（应用输入）**，即可探索新的测试用例。

### 3. 运行检查

在项目根目录执行：

```sh
backend/.venv/bin/python -m unittest discover -s backend -v
npm --prefix frontend test
npm --prefix frontend run build
```

后端测试包含浏览器运行检查，因此需要先安装 Chromium。要使用当前配置的模型测试真实生成流程，可以执行：

```sh
cd backend
.venv/bin/python check_custom_live.py
```

该集成检查会生成树、图和动态规划的可视化，并消耗 API 额度。

## 生成机制

### 首次生成

```text
题目描述
    ↓
LLM 联合生成算法与自定义绘图代码
    ↓
后端执行样例并记录执行步骤
    ↓
浏览器检查生成的画面
    ↓
必要时修复 → 学生交互界面
```

LLM 同时生成两个相互配合的函数：

- **`solve(input, record)`**：执行算法，记录中间状态及简短说明。
- **`render(root, state)`**：使用自定义 HTML、SVG 或 Canvas 绘制某一个已记录的状态。

联合生成让算法与绘图代码使用一致的状态格式。提示词要求每一步保留完整的必要信息，展示有意义的变化，并维持上下文。例如，遍历树时应保留整棵树，同时高亮当前访问的节点。

后端会用默认输入、可识别的题目样例及额外生成的输入执行算法。对于提供了预期答案的样例，系统会比较实际结果与预期结果。随后，独立的浏览器进程绘制记录的步骤，检查运行错误、空白输出和缺失的声明标签。检查失败时，系统最多尝试修复两次；仍然失败则不返回该可视化。

### 修改输入

**应用新输入不会再次调用 LLM。** 后端使用新输入重新运行已生成的算法，产生新的执行步骤，并用同一套绘图代码进行检查。React 随后展示更新后的可视化。

生成的模块是一个针对当前题目、可以重复使用的程序，而不是固定动画。生成新题目或重新生成当前题目时，才会再次调用 LLM。

### 主要技术组件

| 组件 | 作用 |
| --- | --- |
| React + Vite | 题目输入、自定义数据输入、可视化界面与手动步进控件 |
| Python + FastAPI | 生成请求、模型服务配置、验证与会话管理 |
| QuickJS | 在浏览器之外执行生成的算法代码，并施加资源限制 |
| Playwright + Chromium | 在向学生返回结果前运行生成的画面 |
| 隔离的 iframe | 展示自定义绘图代码，由外层界面控制输入和步骤切换 |

参考算法保留在后端。前端接收记录的状态与绘图代码。会话保存在内存中，两小时后过期，后端重启也会清除会话。

## 研究范围

这是一个面向小规模、便于观察的输入的本地研究 demo，不用于运行完整规模的 LeetCode 性能测试。样例检查和浏览器执行能够减少错误，但不能证明算法正确，也不能保证每一幅画面都准确表达了算法。用于研究实验前，仍需审查生成的可视化。

题目描述会发送给选定的模型服务商。后续自定义输入在本地处理，不会触发新的模型请求。隐藏参考源代码并不意味着学生无法从可视化中推导出算法；这种探索本身就是预期学习体验的一部分。
