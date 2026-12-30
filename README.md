<!-- The images are drawn by scripts/build.py. -->

<a href="https://www.bilalirfanportfolio.online"><img src="./assets/hero.svg" width="100%" alt="Bilal Irfan, Applied AI and Software Engineer. I build AI features, and the backend code that checks their work."></a>

<p align="center">
  <a href="https://www.bilalirfanportfolio.online">Portfolio</a> &nbsp;·&nbsp;
  <a href="https://www.bilalirfanportfolio.online/BilalIrfan_Resume.pdf">Resume</a> &nbsp;·&nbsp;
  <a href="https://www.linkedin.com/in/bilalirfancontact/">LinkedIn</a> &nbsp;·&nbsp;
  <a href="https://x.com/biloo0_2">X</a> &nbsp;·&nbsp;
  <a href="mailto:bilalirfancontact@gmail.com">Email</a>
</p>

I'm a software engineer in Karachi with about two years of building Python backends, now focused on applied AI. At KNYSYS I've built LLM features that grade scanned exams and screen incoming email, more than 69,500 messages so far. Code checks what the model returns, and people review anything doubtful.

### Projects

<p align="center">
  <a href="https://bilalirfancontact.github.io/rbac-rag-bench/"><img src="./assets/rbac-rag-bench.svg" width="50%" alt="RBAC RAG Bench: told to keep secrets, the AI leaked 22 of 125 times. Filtered by role first, it leaked none."></a><a href="https://github.com/BilalIrfanContact/hex/tree/feat/android-floating-hinglish/android"><img src="./assets/hex-android.svg" width="50%" alt="Hex for Android: offline dictation in Roman Urdu and English."></a>
  <a href="https://get.sketchnote.workers.dev"><img src="./assets/sketchnote.svg" width="50%" alt="Sketchnote: say it once, paste it once. Talk and draw on your screen, and your coding agent gets the words and the pictures."></a><a href="https://askmydoc-drab.vercel.app"><img src="./assets/askmydoc.svg" width="50%" alt="AskMyDoc: answers from a 10-K, with every number checked."></a>
</p>

**RBAC RAG Bench** tests seven ways to search half a million company documents. Hybrid search got 27.4% of answers right, against 16.0% for vector search. Telling the model to keep secrets still leaked 22 of 125, so filter by role before you search. [Results](https://bilalirfancontact.github.io/rbac-rag-bench/) · [Code](https://github.com/BilalIrfanContact/rbac-rag-bench)

**Hex for Android** is my fork of [Hex](https://github.com/anomalyco/hex), with a floating mic that works over any keyboard. I compared five speech models on a Pixel 7a, then added a small language detector that cut English word errors from 18.5% to 7.4%. [Download](https://github.com/BilalIrfanContact/hex/releases/latest) · [Code](https://github.com/BilalIrfanContact/hex/tree/feat/android-floating-hinglish/android)

**Sketchnote** matches what you say to what you draw on your Linux screen, then pastes the notes and cropped pictures into a coding agent with one Ctrl+V. It's a Rust service and a GNOME Shell extension. [Website](https://get.sketchnote.workers.dev) · [Code](https://github.com/BilalIrfanContact/sketchnote)

**AskMyDoc** answers questions about a company's 10-K and does the math with a calculator, not the model. On a test set I ran once, it got 21 of 26 answers right and refused all 8 questions the filing couldn't answer. [Try it](https://askmydoc-drab.vercel.app) · [Code](https://github.com/BilalIrfanContact/AskMyDoc)

### Open source

I've had fixes merged into [OpenClaw](https://github.com/openclaw/openclaw/pulls?q=is%3Apr+author%3ABilalIrfanContact+is%3Amerged), including one for [answered messages repeating in the model's context](https://github.com/openclaw/openclaw/pull/186081) and one for [MCP filters that silently hid tools](https://github.com/openclaw/openclaw/pull/186108). I've also had fixes merged into [T3 Code](https://github.com/pingdotgg/t3code/pulls?q=is%3Apr+author%3ABilalIrfanContact+is%3Amerged) and [Bulwark MCP](https://github.com/churik5/bulwark-mcp/pull/7).

### Stack

**AI** &nbsp; RAG, hybrid search, LLM evaluation, structured outputs, on-device inference, MCP<br>
**Backend** &nbsp; Python, FastAPI, Django, Celery, Odoo, PostgreSQL, MongoDB, Redis, RabbitMQ<br>
**Also** &nbsp; TypeScript, Rust, Kotlin, Docker, GCP, Linux
