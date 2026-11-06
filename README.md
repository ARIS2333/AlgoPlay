# Structura

**English** | [简体中文](README.zh-CN.md)

## Overview

Structura is a research prototype that turns programming problems into interactive algorithm visualizations for undergraduate data structures and algorithms education.

Students enter a problem, generate a visualization, and explore it by changing the input and stepping through execution. The goal is to help students understand how data structures and algorithms behave so they can implement their own solutions, without directly presenting the reference solution code.

### Features

- **Problem-specific visualizations:** An LLM generates algorithm and drawing code for the submitted problem, rather than selecting a predefined animation.
- **Editable inputs:** Students can experiment with different arrays, trees, graphs, and other inputs through labeled fields.
- **Manual exploration:** Move forward or backward, restart, or jump to a particular execution step.
- **Flexible visual representations:** Generated HTML, SVG, or Canvas can combine structures, pointers, highlights, and intermediate states as needed.
- **Example library:** Seven introductory examples cover linked lists, stacks, trees, heaps, sorting, graphs, and dynamic programming.
- **Generation checks and repair:** The backend checks recognized example answers and runs the generated visualization in a browser before returning it.
- **Provider selection:** Use OpenAI or Qwen through their respective Python SDKs.

The generation prompts target common undergraduate data structures and algorithm techniques, including recursion, backtracking, hashing, and union-find. These are not a fixed whitelist; students can also try other problems. Support and correctness depend on the generated module and are not guaranteed for every LeetCode problem.

## Local development

### Prerequisites

- Python 3.11 or later
- Node.js 20 or later and npm
- An API key and model access for OpenAI or DashScope

### 1. Set up the backend

From the project root:

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

For a new setup, copy the configuration template:

```sh
cp .env.example .env
```

If `backend/.env` already exists, edit it instead of overwriting it. Select one active provider block and fill in your credentials and model name.

**OpenAI configuration:**

```dotenv
PROVIDER=openai
API_KEY=your-openai-key
BASE_URL=https://api.openai.com/v1
MODEL=your-model-name
REASONING_EFFORT=low
```

The OpenAI adapter uses the Responses API. Choose a model that supports the configured reasoning effort and JSON output.

**DashScope configuration:**

```dotenv
PROVIDER=dashscope
API_KEY=your-dashscope-key
BASE_URL=https://your-workspace.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
MODEL=your-model-name
```

Use the endpoint and model available to your account. The DashScope adapter converts the compatible endpoint to the native SDK endpoint on the same host. Keep only one provider configuration active; comment out the other block. Credentials stay in the backend, and `.env` is excluded from Git.

Start the backend from `backend/` with the virtual environment active:

```sh
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Restart the backend after changing `.env`.

### 2. Start the frontend

In a second terminal, from the project root:

```sh
cd frontend
npm ci
npm run dev
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173). The development server forwards API requests to the backend on port 8000.

Enter a problem or select one from the example library, then click **Generate visualization**. Once generated, edit the input and click **Apply input** to explore another case.

### 3. Run checks

From the project root:

```sh
backend/.venv/bin/python -m unittest discover -s backend -v
npm --prefix frontend test
npm --prefix frontend run build
```

The backend suite includes browser-based checks, so Chromium must be installed. To test generation against your configured model:

```sh
cd backend
.venv/bin/python check_custom_live.py
```

This integration check generates tree, graph, and dynamic programming visualizations and uses API credits.

## How generation works

### First generation

```text
Problem statement
    ↓
LLM generates algorithm + custom renderer together
    ↓
Backend executes examples and records execution steps
    ↓
Browser checks the generated drawings
    ↓
Repair if necessary → interactive student workspace
```

The LLM jointly generates two cooperating functions:

- **`solve(input, record)`** runs the algorithm and records intermediate states with short explanations.
- **`render(root, state)`** draws one recorded state using custom HTML, SVG, or Canvas.

Generating them together gives the algorithm and renderer a shared state format. The prompt asks for complete snapshots, meaningful changes, and persistent context—for example, keeping the whole tree visible while highlighting the node being visited.

The backend executes the algorithm on the sample, recognized problem examples, and additional generated inputs. It compares results against supplied expected answers where available. A separate browser process then draws the recorded steps and checks for runtime errors, empty output, and missing declared labels. Failures can trigger up to two repair attempts before generation is rejected.

### Changing the input

**Applying a new input does not call the LLM again.** The backend reruns the already-generated algorithm, produces new execution steps, and checks them with the same renderer. React then displays the updated visualization.

The generated module is a reusable program for that problem, not a fixed animation. Generating a new problem or regenerating the current one calls the LLM again.

### Main components

| Component | Role |
| --- | --- |
| React + Vite | Problem entry, editable inputs, visualization workspace, and manual step controls |
| Python + FastAPI | Generation requests, provider configuration, validation, and session handling |
| QuickJS | Executes generated algorithm code separately from the browser, with resource limits |
| Playwright + Chromium | Runs generated drawings before they reach the student |
| Isolated iframe | Displays custom drawing code while the host UI controls input and navigation |

The reference algorithm stays on the backend. The frontend receives recorded states and renderer code. Sessions are stored in memory and expire after two hours or a backend restart.

## Research scope

This is a local research demo designed for small, inspectable inputs, rather than full-scale LeetCode benchmarks. Example checks and browser execution reduce failures but do not prove algorithmic correctness or that every drawing faithfully represents the algorithm. Generated visualizations still need review before use in a study.

Problem statements are sent to the selected model provider. Subsequent custom inputs are processed locally without another model request. Hiding reference source code does not prevent students from inferring an algorithm through the visualization—that exploration is part of the intended learning experience.
