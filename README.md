# Structura

React + Python research prototype for problem-specific CS2 visualization scaffolding.

## Run locally

Python 3.11+ and Node 20+ recommended. Run in two terminals:

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
cp .env.example .env
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

```sh
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173. Enter a problem or choose one from the seven-category example library.

Configure the active block in `backend/.env` and restart the backend:

```dotenv
PROVIDER=openai
API_KEY=your-key
BASE_URL=https://api.openai.com/v1
MODEL=gpt-6.1-sol
REASONING_EFFORT=low
```

`PROVIDER=openai` selects the official OpenAI Python SDK and Responses API with `store=False`. `gpt-6.1-sol` does not support `none` or `minimal` reasoning; `low` is its minimum. The adapter rejects unsupported settings rather than silently changing the model. No temperature parameter is sent to OpenAI. Reference: https://developers.openai.com/api/docs/models/gpt-6.1-sol

To use Qwen, comment out the OpenAI block and uncomment the preserved DashScope block:

```dotenv
PROVIDER=dashscope
API_KEY=your-qwen-key
BASE_URL=https://your-workspace.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
MODEL=qwen3.8-flash
```

The DashScope adapter converts `/compatible-mode/v1` to native `/api/v1` on the same host and disables thinking for Qwen. Both SDKs stay installed. Provider errors never trigger a cross-provider or cross-model fallback. Keys remain server-side; `.env` is ignored by Git. The example config contains no real credentials.

## Current research-demo pipeline

The default student path is `POST /api/visualizations`:

1. One model call jointly designs ordinary JavaScript `solve(input, record)` and custom `render(root, state)`, with editable input, field hints and up to four probes. Prompt guidance covers undergraduate data structures and algorithm families without a template whitelist. HTML DOM, SVG and Canvas are allowed.
2. The private runner executes the sample, supplied examples and probes, comparing supplied expected answers. Each snapshot includes state, caption and visible semantic labels. All snapshots must be self-contained.
3. A disposable Playwright Chromium process executes every recorded frame in the same isolated HTML shell used by React. It checks drawing errors, empty output and missing text labels, and redraws initial states after final states. Browser failures and wrong answers trigger up to two repair attempts. Algorithm failures repair the whole module; drawing failures repair the renderer using the full existing module and the specific failed state, not three sampled snapshots.
4. React owns labeled inputs, Apply input, Previous, Next, Start over and a step scrubber. The problem collapses after generation. Unapplied input edits are explicitly indicated. Validation details are collapsed. Custom inputs execute and browser-check the same module without another LLM call; failed inputs leave the previous visualization intact.

Algorithm code and final test outputs are not included in student responses. The browser receives snapshots and renderer source only. This avoids exposing a complete reference implementation, but visual behavior can still communicate an algorithm. Generated captions can also disclose more than desired; pedagogical suitability still needs review.

The runner uses QuickJS-NG in a separate Python process, without Python callbacks or JS host bindings (no process/env, filesystem, network or DOM). Child environment excludes credentials. Limits: one CPU second, three wall-clock seconds, 32 MB JS heap, 512 KB stack, 300 snapshots, 40 KB per snapshot, 1.5 MB trace, 8 KB input, 60 items per collection. These are practical local-demo limits, not a hardened production security boundary or support for full LeetCode input scale. Sessions are in memory, capped at 30, and expire after two hours/restart.

The renderer is a sandboxed iframe without same-origin permission. A prepended CSP denies network, frames, workers, objects and form actions. Only messages from that iframe can report render errors/readiness. React sends one recorded snapshot at a time. Browser checks run in a disposable process with a 45-second deadline and denied network requests. Visible-label assertions are model-authored, not an independent semantic oracle: matching labels does not prove that edges, positions or Canvas pixels are correct. They can catch missing state/read errors but cannot guarantee faithful drawings. Instructor review remains necessary; generated browser code is not a hardened production boundary.

Supplied examples use exact structured output comparison; this does not cover every valid-answer predicate (e.g. arbitrary valid paths, unordered outputs, floating tolerance). Chinese/English assignment-style JSON examples are extracted where recognized; unsupported formats may yield no example checks. The UI reports the actual counts and does not claim correctness beyond those tests. No independent universal oracle or formal verification is provided.

The old whole-page HTML experiment remains at `/api/html-experiment`; the old bounded DSL remains at `/api/lessons` for comparison. Neither is the student UI default. No production infrastructure or multi-agent orchestration was added.

Manual paid API check for rotation, graphs and DP, including additional expected-answer cases:

```sh
cd backend
.venv/bin/python check_research_live.py
# Tree (including the reported custom input), graph, DP and browser checks:
.venv/bin/python check_custom_live.py
```

## Legacy architecture

Problem → LLM-generated private JSON algorithm + presentation metadata → bounded Python interpreter → immutable state snapshots → reusable React visualizers. Custom inputs rerun the same algorithm without another model call. The reference algorithm never appears in student API responses. This deliberately avoids executing generated HTML, JavaScript, or Python.

The model adapts the algorithm, displayed variables, captions and view types for the problem. It is not limited to choosing one of the demos. Presentation primitives include arrays, stacks, queues, pointer-index tables, directed adjacency graphs/trees, heaps (array order), and dictionaries. This is a structured representation approach, not arbitrary visual code generation. Rich pointer diagrams, hierarchical tree layouts, and novel visual primitives can be added independently of algorithm generation.

Private instruction language: `set`, `put`, `append`, `pop`, `if`, `while`, `emit`. Expressions use an AST allowlist including safe `str()` conversion for graph node IDs, lazy conditional expressions, and bounded list/string repetition (up to 4,000 elements and the existing state size limit); writable container paths such as `adjacency[u]` are resolved through data indexing only, with input mutation and attribute access blocked; no eval/exec, file access, imports, arbitrary calls or generated-code execution. Limits: 10,000 interpreter operations, 400 frames, 8 KB input, 40 KB state, 15 nested blocks. Generated lessons are executed before publication. On a validation or execution failure, the backend sends the private generated algorithm and an internal diagnostic back to the selected provider for repair, with at most three total generation attempts. Library problems are checked against their listed inputs and expected outputs before publication. For pasted problems, the backend also extracts explicit JSON-compatible examples in common Chinese/English assignment notation (for example nums = [...], k = 3, Output: [...]) and checks the declared final result variable against those outputs. Unsupported example formats are skipped; this is not a full natural-language parser or correctness proof. No canned solution is substituted. If all attempts fail, the student gets an actionable generation error without private code or internal diagnostics. This checks executability, not semantic correctness. Sessions are in-memory, expire after two hours, capped at 100, and disappear on restart. Use one backend worker for this prototype.

## Learning flow

Enter a programming problem and generate a visualization. Use Previous, Next step, and Reset to inspect execution at your own pace. Edit labeled input fields and run again to compare behavior. Lists accept comma-separated values, scalar fields accept numbers or text, and edge lists accept one comma-separated pair per line. The frontend converts these fields into the backend JSON contract. There is no autoplay, playback speed setting, upload flow, reflection panel, or session export.

The example library has one Easy/Medium problem per category: List, Stacks, Tree, Heaps, Sorting, Graphs, and Dynamic Programming. Open a problem to read its description, input format, examples, expected outputs, and constraints; select “Use this problem” to load its full statement into the lab. Generating then uses the same selected-provider pipeline as any student-entered problem. Statements are original adaptations with links to the corresponding LeetCode problem. Input sizes are reduced for manageable visual traces. Legacy curated trace fixtures remain backend-only for regression tests.

## Validation and research boundaries

All displayed frames come from the interpreter. Sample execution is checked before publishing an AI lesson. This establishes execution consistency, **not algorithmic correctness**. Only supplied example outputs are checked automatically; no general independent oracle, formal verifier, or instructor approval workflow is implemented yet. The LLM may misunderstand a problem or produce semantically incorrect logic or captions. AI lessons require instructor review before research deployment. The visuals reveal algorithm behavior intentionally; hiding source is not a guarantee against solution inference or instruction leakage in natural-language captions.

The backend stack test fixture accepts only `(` and `)` per its problem statement; graph examples require string node IDs and adjacency entries for every referenced node. Custom JSON should follow the generated sample's shape. Backend size and operation limits apply; generated lessons do not yet have per-problem JSON input schemas.

This is a local prototype: no login, deployment hardening, institutional consent workflow, durable storage, or automated pedagogy evaluation. Custom problem text is sent to the selected service (OpenAI or Alibaba Cloud Qwen) through its SDK; custom test inputs are processed locally. Model access depends on your API account. API reference: https://www.alibabacloud.com/help/en/model-studio/deep-thinking

## Checks

```sh
cd backend
.venv/bin/python -m unittest -v
cd ../frontend
npm test
npm run build
```

Useful next research steps: instructor-provided test oracles and property checks, validated input schemas, accessibility studies, and a consented study comparing code-only, static, and interactive scaffolding.

Manual paid API integration check (current provider, six rotation cases):

```sh
cd backend
.venv/bin/python check_provider_live.py
```
