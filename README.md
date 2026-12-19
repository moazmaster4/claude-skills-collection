# Agent Skills — field-tested workflows

A collection of 45 standalone skills for AI agents, each in its own folder under
`skills/`. Every skill here comes from a workflow that was actually used on a
real task, then generalized: no private names, accounts, prices, or data.
Where a method has hard limits, the skill says so plainly instead of
promising what it cannot guarantee.

## Media and social

| Skill | What it does |
|---|---|
| [youtube-transcripts](skills/youtube-transcripts/) | Get the transcript of a YouTube video for research, study, summarization, or RAG |
| [instagram-public-media](skills/instagram-public-media/) | Download known public Instagram posts and reels for study, archiving, or analysis, without logging in |
| [social-account-to-text](skills/social-account-to-text/) | Turn a whole public social-media account into searchable text — one text file per post, combining spoken words from video, OCR of images and carousels, and captions — for research, study, or RAG |
| [local-whisper-transcription](skills/local-whisper-transcription/) | Transcribe audio or video locally with faster-whisper when no captions exist |
| [watch-video-properly](skills/watch-video-properly/) | Actually watch a video before answering about it — extract frames with ffmpeg, transcribe the audio, search the transcript by keyword and timestamp, and pull the exact frame at the moment that matters |
| [telegram-files-to-text](skills/telegram-files-to-text/) | Pull the files from a Telegram chat or study bot — with the account owner's consent and their own sign-in — download them to the agent's machine, extract their text, and turn them into a unit map and a question bank for study |

## Wiki and knowledge

| Skill | What it does |
|---|---|
| [wiki-concept-extraction](skills/wiki-concept-extraction/) | Decompose one raw source (article, transcript, book chapter, post) into numbered concept pages — one file per distinct idea, with the source's evidence kept inside each page — so the raw source can later be discarded without losing its substance |
| [wiki-concept-deepening](skills/wiki-concept-deepening/) | Merge many small concept pages about the same topic, written from different sources, into one standalone deepened page |
| [coverage-counter](skills/coverage-counter/) | Count pipeline coverage honestly: how many of N inputs are actually done |
| [wiki-quality-lint](skills/wiki-quality-lint/) | Run one structural quality lint over a large set of generated concept or wiki pages: frontmatter, broken links, language leakage, unsourced numbers, and duplicated closing formulas |
| [master-making](skills/master-making/) | Build a master layer over thousands of deepened pages: one main master for the general picture whose sections point to specialized masters by file path |
| [course-from-masters](skills/course-from-masters/) | Turn a knowledge base of masters into a sequential course of lessons without inventing numbers or attributing claims to sources |
| [persona-rag](skills/persona-rag/) | Answer questions in the voice of one author or domain persona over a wiki-plus-RAG stack: a separate dataset per persona, a mandatory persona filter, and literal citation to raw passages |
| [wiki-structure](skills/wiki-structure/) | Lay out the file structure and conventions of a layered knowledge wiki: raw sources, concept pages, deepened pages, masters, and topic indexes |
| [wiki-asking](skills/wiki-asking/) | Answer questions from a layered wiki correctly: search the topic index, read the relevant masters in full, attribute numbers to their conditions, and never invent |

## Markets, agencies, and thinking

| Skill | What it does |
|---|---|
| [thinking-protocol](skills/thinking-protocol/) | A 12-rule protocol for calibrating effort, evidence, and verification on any task, for any model or agent |
| [decision-system](skills/decision-system/) | Make a complex decision with trade-offs and numbers without jumping to a favorite answer |
| [agency-market-kill-gates](skills/agency-market-kill-gates/) | Choose an agency or B2B service market by written kill gates applied before any ranking |
| [competitor-census](skills/competitor-census/) | Count and classify the competitors actually operating in a market before claiming a gap or white space exists |
| [decision-maker-channel-audit](skills/decision-maker-channel-audit/) | Before building any outreach system, check whether the actual decision-makers in your target market are reachable on the channel you plan to use — their own email, WhatsApp, or social account, not a general company inbox |
| [sales-test-scorecard](skills/sales-test-scorecard/) | Test whether anyone will buy a service before building it, using a small outreach batch judged by a scorecard written before the first message is sent |
| [answer-scope-before-building](skills/answer-scope-before-building/) | Answer a how, steps, or explanation question at the depth asked, without silently turning it into a build |

## Video and design

| Skill | What it does |
|---|---|
| [video-style-how-its-made](skills/video-style-how-its-made/) | Learn how an unfamiliar video style is actually made before producing anything in it |
| [visual-reference-comparison](skills/visual-reference-comparison/) | Compare a produced video, image, or design against a reference element by element with measured numbers, frame by frame, instead of overall impressions |
| [study-video-from-sources](skills/study-video-from-sources/) | Turn study sources — a textbook, exam files, lecture notes — into a study video that actually teaches |
| [niche-channel-study](skills/niche-channel-study/) | Study a video niche before entering it |
| [design-verification-loop](skills/design-verification-loop/) | Verify a website or design before delivery and improve it in measured rounds |
| [reverse-engineer-video](skills/reverse-engineer-video/) | Reverse-engineer a reference video with a ready-made analysis tool — sound-effect inventory, transition timing, separated audio stems — then verify every claim by watching and listening yourself, because raw tool verdicts can be wrong |

## Models and developers

| Skill | What it does |
|---|---|
| [model-identity-audit](skills/model-identity-audit/) | Check whether a model sold through a gateway or proxy is plausibly what its label claims |
| [agent-waves](skills/agent-waves/) | Run many parallel agents or model calls in controlled waves with a ledger and backoff, instead of one simultaneous burst that rate-limits, fails together, and loses track of what finished |
| [parallel-build-supervision](skills/parallel-build-supervision/) | Supervise a long parallel build — many agents or workers producing files over hours — without collisions, silent death, or false recovery claims |
| [openai-compatible-bridge](skills/openai-compatible-bridge/) | Build a small local bridge that exposes a chat service you have an account with through an OpenAI-compatible API, so tools that speak that protocol can use it |
| [proxy-watchdog](skills/proxy-watchdog/) | Monitor local proxies and the services behind them, and recover them in dependency order when they die |
| [metered-model-budgeting](skills/metered-model-budgeting/) | Run credit-metered model sessions without burning the balance mid-task |
| [cross-model-handoff](skills/cross-model-handoff/) | Hand complete work to another model, account, or person and prove it arrived complete |
| [independent-second-opinion](skills/independent-second-opinion/) | Get a genuinely independent judgment from another model or executor without contaminating it |
| [external-model-delegation](skills/external-model-delegation/) | Delegate a task to an external model or agent service and accept its output only after verification |
| [prompt-protocol-ab-test](skills/prompt-protocol-ab-test/) | Test whether a thinking protocol, system prompt, or prompting technique actually improves output, with a fair A/B design |

## Practical life

| Skill | What it does |
|---|---|
| [verified-current-job-search](skills/verified-current-job-search/) | Search for jobs that are current, open, and actually fit the candidate |
| [local-informal-transport](skills/local-informal-transport/) | Verify a local informal transport route — microbuses, shared taxis, village lines — before giving directions |
| [ambiguous-meeting-point](skills/ambiguous-meeting-point/) | Verify an ambiguous meeting point — a bridge, square, station, or landmark whose name also exists in another city — before building any route to it |
| [study-question-bank](skills/study-question-bank/) | Build a classified question bank and short recall quizzes from a student's own source material — a textbook, lecture files, or notes |
| [verify-download-destination](skills/verify-download-destination/) | Prove which browser and device will receive files before downloading anything from a signed-in site |
| [silent-scheduled-checks](skills/silent-scheduled-checks/) | Run recurring checks that stay silent while things are healthy and speak only on a defined, measurable failure |
| [net-pay-and-trial-decision](skills/net-pay-and-trial-decision/) | Compare a job offer by its real monthly net, not its headline number, and turn "should I stay or leave" into a measured trial |

## How to use a skill

Copy a skill folder into your agent's skills directory, or paste its
`SKILL.md` into the agent's instructions for the task. Each `SKILL.md` is
self-contained: purpose, inputs, workflow, failure modes, and a verification
checklist.

## Ground rules shared by all skills

- Measure before claiming. A count, a price, or a "done" needs evidence.
- State limits in the output, not in a footnote nobody reads.
- Never embed credentials, cookies, or tokens in code or skill files.
- Respect platform terms and content owners' rights; these skills are for
  study, research, and your own material.
- Nothing here sends, publishes, or contacts anyone on its own. Actions that
  leave your hands stay behind an explicit human decision.

## License

MIT — see [LICENSE](LICENSE).
