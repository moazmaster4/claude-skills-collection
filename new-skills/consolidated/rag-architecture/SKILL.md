---
name: rag-architecture
description: "Design, build, and tune retrieval-augmented generation (RAG) pipelines. Use when the user asks to design a RAG system or retrieval pipeline, choose an embedding model, pick a vector database (Pinecone, Qdrant, Weaviate, pgvector, Chroma), decide a chunking strategy, improve retrieval precision or recall, add reranking or hybrid search, build a knowledge base or semantic search, evaluate retrieval with precision@k / recall@k / MRR / NDCG, or fix a RAG system that retrieves the wrong documents or hallucinates."
version: "2.0.0"
metadata:
  source_member: rag-architect
  consolidation: single-member family, verified and strengthened
  tools:
    - rag_pipeline_designer.py
    - chunking_optimizer.py
    - retrieval_evaluator.py
---

# RAG Architecture

Everything needed to design, implement, evaluate, and tune a production
retrieval-augmented generation pipeline: chunking, embeddings, vector storage,
retrieval and reranking, query transformation, context assembly, evaluation,
and the cost/safety patterns that keep it running.

Consolidated from the `rag-architect` skill. All three working scripts are
bundled here and run with Python 3 standard library only — no `pip install`.

## When to use

Reach for this skill when the task is any of these:

- Designing a new RAG pipeline from scratch, or producing an architecture and
  component Bill of Materials from a requirements profile.
- Choosing a chunking strategy for a specific corpus, or diagnosing chunks that
  split mid-sentence / mid-thought / lose context.
- Selecting an embedding model, or deciding self-hosted vs API.
- Selecting a vector database, or deciding whether pgvector is enough.
- Improving retrieval quality: low precision, low recall, wrong documents,
  vocabulary mismatch, "the answer isn't in the retrieved context."
- Adding hybrid retrieval (dense + sparse), score fusion, or reranking.
- Evaluating a retrieval system with IR metrics, or building a ground-truth
  evaluation set.
- Cost, latency, caching, or guardrail patterns for a live RAG service.

Do **not** use this for: pure prompt engineering with no retrieval step, or
fine-tuning a generator (out of scope — this skill treats the generator as a
fixed component).

## What is in this skill

| File | Purpose | Invoked as |
| --- | --- | --- |
| `rag_pipeline_designer.py` | Takes a requirements JSON, produces a full pipeline design: chunking, embedding, vector DB, retrieval, reranking, evaluation, monthly cost, Mermaid architecture diagram, config templates. | `python3 rag_pipeline_designer.py requirements.json -o design.json` |
| `chunking_optimizer.py` | Runs multiple chunking strategies over a document corpus, measures size distribution / boundary quality / vocabulary statistics, and recommends a strategy. | `python3 chunking_optimizer.py ./corpus -o chunking.json -v` |
| `retrieval_evaluator.py` | Computes precision@k, recall@k, MRR, NDCG@k over a query set with ground truth, using a bundled TF-IDF baseline retriever; produces failure analysis and improvement recommendations. | `python3 retrieval_evaluator.py queries.json ./corpus ground_truth.json -o eval.json` |

All three are copied into this skill directory and are self-contained.

## Modes

The source member solves RAG work through four distinct approaches. Keep them
separate in your head — they answer different questions.

**Mode A — Greenfield design (requirements → architecture).**
Use `rag_pipeline_designer.py`. Input is a requirements profile; output is a
component-level design plus cost projection. Best when starting from a blank
page, or when producing a written design for review. Requires a requirements
JSON with these fields (fields with defaults may be omitted):

```json
{
  "document_types": ["technical", "text"],
  "document_count": 50000,
  "avg_document_size": 4000,
  "queries_per_day": 800,
  "query_patterns": ["factual", "conversational"],
  "latency_requirement": "interactive",
  "budget_monthly": 500,
  "accuracy_priority": 0.85,
  "cost_priority": 0.4,
  "maintenance_complexity": "low",
  "existing_postgres": true,
  "multilingual": false,
  "max_context_tokens": 8192
}
```

Scale is derived from `document_count` and `queries_per_day`: small < 1M docs
and < 1K queries/day; medium < 100M docs and < 100K queries/day; large above
that. `latency_requirement` is one of `real_time` (< 100ms), `interactive`
(< 500ms), `batch` (> 1s acceptable).

**Mode B — Corpus-driven chunking tuning.**
Use `chunking_optimizer.py` over the actual corpus. This is empirical and
always preferred over guessing a chunk size: the recommendation is grounded in
measured boundary quality and size distribution of *your* documents. Feed it
the real document directory, not a sample, when the corpus is heterogeneous.

**Mode C — Retrieval evaluation.**
Use `retrieval_evaluator.py` with a query set and ground-truth relevance
judgments. Answers "is my retrieval any good?" with numbers, and names failure
patterns (vocabulary mismatch, query specificity, low recall at depth).

**Mode D — Advisory knowledge lookup.**
Use the component knowledge tables below when the question is a single
decision ("which vector DB?", "what overlap?") and running a tool is overkill.

**Chaining the modes is the intended workflow**: Mode A produces a starting
design → Mode B tunes chunking on the real corpus → Mode C measures whether
retrieval actually improved. Never accept Mode A or Mode B output as final
without a Mode C measurement.

## Conflict resolutions (decision rules)

The source material gave internally inconsistent advice in several places.
These are the resolutions to follow.

**R1. Overlap guidance — use the tiered rule, not the flat one.**
The skill body said "10-20% overlap." The chunking comparison reference instead
gives a tier: 0% when context bleeding is harmful; 5-10% general purpose;
15-20% when context preservation is critical; 25%+ rarely beneficial and
materially raises storage cost. *Resolution: use the tier.* The flat 10-20% is
a special case of "medium" and would steer every project to the high side.
`chunking_optimizer.py` defaults (50-100 chars on 512-1500-char chunks ≈
3-20%) span the whole tier — set overlap deliberately as a percentage of chunk
size, not as a fixed character count.

**R2. Embedding model for quality — `text-embedding-3-large` or `bge-m3`, not `ada-002`.**
The skill body listed `text-embedding-ada-002` as the "quality model"; the
bundled benchmark ranks it 4th (NDCG@10 0.578) behind `text-embedding-3-large`
(0.594), `bge-large-en-v1.5` (0.588), and `e5-large-v2` (0.582). The pipeline
designer script also recommended non-existent model IDs (`code-search-ada-002`,
`sentence-transformers/code-bert-base`, `sentence-transformers/scibert-nli`).
*Resolution (applied to the bundled copies):* the designer now emits
`openai-text-embedding-3-large` for high-accuracy API, `microsoft/codebert-base`
for code, `allenai/scibert_scivocab_uncased` for scientific, `BAAI/bge-m3` when
hybrid retrieval is in scope (m3 emits dense + sparse + multi-vector in one
pass, making hybrid a one-model operation), and `all-MiniLM-L6-v2` only for
cost-sensitive or genuinely low-accuracy cases. See "Confidence" below — all of
these rankings are 2024-vintage and must be re-verified before purchase.

**R3. Small scale must not force the weakest embedding model.**
The designer's embedding branch picked `all-MiniLM-L6-v2` whenever scale was
SMALL, which overrode an `accuracy_priority` of 0.85. A small corpus with
high accuracy needs is exactly where a strong model is affordable.
*Resolution (applied):* the SMALL branch now requires that accuracy is not
high before downgrading.

**R4. pgvector only when Postgres already exists.**
The designer recommended pgvector for small + low-maintenance with the
rationale "leverage existing PostgreSQL infrastructure" — but never checked
whether Postgres existed. Adopting Postgres *to avoid* a vector store is
backwards. *Resolution (applied):* new optional `existing_postgres` field
(defaults `false`); pgvector is only recommended when it is `true`. Otherwise
small + low-maintenance now routes to self-hosted Qdrant.

**R5. Hybrid score fusion — default to RRF, not weighted blending.**
The designer emitted `dense_weight: 0.7 / sparse_weight: 0.3` as a fixed
default. Cosine similarity and BM25 scores live on different scales, so
weighted blending silently lets one side dominate unless scores are calibrated.
*Resolution (applied):* the designer now emits `fusion: "rrf"` with `rrf_k: 60`
as the default for hybrid. Use weighted fusion only when both score
distributions are normalized against the same reference.

**R6. Evaluation thresholds — use the framework reference's tiered targets, not the skill body's flat ones.**
The skill body gave flat targets (faithfulness > 0.90, context relevance > 0.8,
answer relevance > 0.85). The evaluation framework reference is more precise and
splits by system type. *Resolution:* adopt the tiered table below, and treat the
flat numbers as superseded.

| Metric | Factual / high-stakes | General applications |
| --- | --- | --- |
| Faithfulness | > 0.95 | > 0.85 |
| Answer relevance | > 0.8 (focused) | > 0.7 (comprehensive) |
| Context relevance (top-5 avg) | > 0.7 | > 0.7 |
| Context precision (sentence-level) | > 0.6 | > 0.6 |
| Context recall | > 0.8 | > 0.8 |
| Precision@1 | > 0.7 | > 0.7 |
| Precision@5 | > 0.5 | > 0.5 |
| Precision@10 | > 0.3 | > 0.3 |
| Recall@10 | > 0.8 | > 0.8 |
| Recall@20 | > 0.9 | > 0.9 |
| MRR | > 0.8 excellent | > 0.6 good |
| NDCG@5 | > 0.7 | > 0.7 |
| NDCG@10 | > 0.6 | > 0.6 |

**R7. Chroma's production ceiling is scale-dependent, not absolute.**
The skill body said Chroma is "not suitable for production scale"; the designer
recommended it for small + cost-sensitive deployments. *Resolution:* both are
conditionally true. Use Chroma for prototyping, CI, and bounded small-scale
production (single-node, millions of vectors or fewer). Do not use it where you
need horizontal scaling, high concurrency, or multi-node durability — that is
what "production scale" meant.

**R8. Read the coherence score in `chunking_optimizer.py` backwards.**
The script's "semantic coherence" is Jaccard word-set overlap between adjacent
chunks, not a semantic measure. High adjacent overlap usually signals
redundancy or excessive overlap; low overlap usually signals a clean topical
break. *Resolution (documented in the script):* treat the metric as a
redundancy signal and never select a chunking strategy on it alone — confirm
with retrieval metrics from Mode C.

## Step-by-step procedure

1. **Gather requirements.** Document types, document count, average document
   size, queries/day, query patterns, latency target, monthly budget,
   accuracy priority (0-1), cost priority (0-1), maintenance complexity,
   whether Postgres is already in the stack, language needs. Ask for numbers;
   do not guess them.
2. **Analyze the corpus.** At minimum: file formats, structure (headings?
   prose? code?), size distribution. Run `chunking_optimizer.py` over it to
   get a data-grounded chunking recommendation and inspect the sample chunks
   by eye.
3. **Produce the baseline design.** Write the requirements JSON and run
   `rag_pipeline_designer.py -o design.json`. Read the Mermaid diagram and
   the config templates; sanity-check the monthly cost against the stated
   budget.
4. **Apply the decision rules above** to the design output — especially R1
   (overlap as a percentage), R2/R3 (embedding model), R4 (pgvector), R5
   (RRF fusion).
5. **Build the indexing pipeline.** Chunk, attach metadata (source path,
   chunk position, heading hierarchy, timestamps; page numbers and section
   titles where relevant), embed, load into the vector store.
6. **Assemble an evaluation set.** 100+ queries minimum for a basic read,
   1000+ for robust comparison. Stratify by type (factual, analytical,
   conversational) and include edge cases: ambiguous queries and queries with
   no valid answer. Ground truth = relevant doc IDs per query plus a reference
   answer where you measure generation.
7. **Measure retrieval.** Run `retrieval_evaluator.py`. If it uses the bundled
   TF-IDF baseline, swap in your real retriever — the bundled one exists so the
   metrics work offline, not as a production baseline.
8. **Iterate on the weakest link**, using the failure analysis as the agenda:
   low precision@1 → reranking or query expansion; low recall@10 → larger
   top-k, better embedding, or hybrid; zero-result queries → vocabulary
   mismatch or missing content; relevant docs at ranks 6-10 → raise the default
   result count. Change one variable per iteration.
9. **Measure generation quality** against the R6 thresholds: faithfulness,
   answer relevance, context precision/recall.
10. **Harden before launch**: caching, fallbacks, guardrails, monitoring
    (latency p50/p95/p99, error rate, retrieval metrics, cost).
11. **Set up continuous evaluation.** Batch re-evaluation weekly at large scale
    / monthly otherwise, regression alerts on metric thresholds, and periodic
    test-set refresh from production queries so the eval set does not drift.

## Component knowledge

### Chunking strategies

| Strategy | Boundary quality | Semantic coherence | Speed | Complexity | Best for |
| --- | --- | --- | --- | --- | --- |
| Fixed-size (char/token) | Poor (breaks mid-sentence) | Low | Fastest | Lowest | Uniform docs, raw throughput |
| Sentence-based | Good | Medium | Fast | Moderate | Narrative text, articles |
| Paragraph-based | Excellent | Good | Fast | Moderate | Well-structured prose, reports |
| Semantic (heading-aware) | Excellent | Excellent | Slow (3-5x fixed) | High | Technical docs, papers |
| Recursive (section→para→sentence→char) | Good | Good | Slow | High | Mixed content types |
| Document-aware | Depends on format | Good | Moderate | Format-specific | PDF/Word/HTML with metadata |

Chunk size: 500-800 chars when retrieval precision dominates; 1000-2000 chars
when the generator needs comprehensive context; always bounded by the embedding
model's context window. Size in tokens for the model boundary, in characters
for human review.

Domain picks: technical docs → semantic (heading-aware), secondary recursive;
scientific papers → semantic, secondary paragraph; news → paragraph, secondary
sentence; legal → paragraph, secondary semantic; code → semantic code-aware
(respect function/class boundaries), secondary recursive; general web →
sentence, secondary paragraph.

Metadata to preserve always: source path, chunk position/sequence, heading
hierarchy, timestamps. Conditionally: page numbers, section titles, author,
document type.

### Embedding models (2024 benchmark — verify before committing)

Tiers by NDCG@10 on the bundled benchmark:

- **High performance (> 0.57):** `text-embedding-3-large` (0.594, 3072 dim,
  API, $1.30/1M tokens), `BAAI/bge-large-en-v1.5` (0.588, 1024 dim, free),
  `intfloat/e5-large-v2` (0.582, 1024 dim, free).
- **Balanced (0.54-0.57):** `all-mpnet-base-v2` (0.543, 768 dim, free),
  `text-embedding-3-small` (0.535, 1536 dim, $0.02/1M), `multi-qa-mpnet-base-dot-v1`.
- **Speed (0.47-0.54):** `all-MiniLM-L12-v2` (0.498), `all-MiniLM-L6-v2`
  (0.476, ~14,200 docs/sec encoding — fastest in the set).

Domain gains over general models measured in the benchmark: SciBERT +15% on
TREC-COVID; CodeBERT +22% on CodeSearchNet. Multilingual:
`paraphrase-multilingual-mpnet-base-v2` degrades only 3.7% across ES/FR/DE
versus 12-17% for the general models.

Deployment patterns: single model (simplest); tiered (fast model for candidate
retrieval, strong model for reranking); domain routing (code → CodeBERT,
scientific → SciBERT, general → general model).

### Vector databases

| Store | Model | Strengths | Watch out for |
| --- | --- | --- | --- |
| Pinecone | Managed | Auto-scaling, real-time performance, metadata filtering | Cost at scale, vendor lock-in |
| Qdrant | Self-hosted | High performance, low memory, payload filtering, clustering | Smaller ecosystem, you operate it |
| Weaviate | Both | GraphQL, multi-modal, automatic vectorization | Learning curve; self-hosted needs ops |
| pgvector | Self-hosted | ACID, joins with relational data, existing Postgres skills | Only a real win when Postgres already runs |
| Chroma | Embedded | Zero setup, local dev, persistence | No horizontal scaling; bounded scale only |

Indexing: HNSW for recall-latency balance; IVFFlat for lower build cost;
quantization and tiered storage to cut cost at scale.

### Retrieval

- **Dense** — embedding cosine similarity; captures semantics and paraphrase;
  misses exact keyword matches.
- **Sparse** — BM25 / TF-IDF / inverted index; exact matching, interpretable;
  fails on vocabulary mismatch.
- **Hybrid** — combine both. Default fusion is **Reciprocal Rank Fusion**
  (RRF, k≈60) because dense and sparse scores are not on a common scale; use
  weighted fusion only with calibrated scores (R5). If the embedding model is
  `bge-m3`, dense and sparse vectors come from one model.
- **Reranking** — two-stage: retrieve top-20 with a cheap method, rerank to
  top-5 with a cross-encoder (`cross-encoder/ms-marco-MiniLM-L-12-v2` is the
  standard pick). Skip it when latency is real-time, accuracy needs are low, or
  it would cost more than 30% of the monthly budget.

### Query transformation

- **HyDE** — generate a hypothetical answer, embed that instead of the query.
  Use when queries and documents differ in style/register.
- **Multi-query** — generate 3-5 query variants, retrieve per variant, merge
  and dedupe. Raises recall at cost and latency.
- **Step-back** — rewrite a specific query to a broader one to pull general
  context ("capital of France" → "European capitals").

### Context assembly

Order most-relevant first, dedupe for diversity, fit the token budget. Compress
when over budget: summarize low-relevance chunks, extract only key facts, or
include only chunks above a relevance threshold rather than truncating blindly.
Include summaries before detail when the generator benefits from orientation.

### Production patterns

- **Caching:** query-level for identical queries, semantic for near-duplicates,
  chunk-level for embeddings; Redis for hot, disk for warm.
- **Streaming:** stream results as available, generate while retrieving, handle
  client disconnect cleanly.
- **Fallbacks:** degrade to simpler retrieval on failure, serve stale cached
  results when retrieval is down, communicate uncertainty to the user.
- **Guardrails:** PII and toxicity filtering on ingest; query sanitization and
  rate limiting at the front door; per-user access control on retrieval;
  source attribution and confidence scoring on output.

### Cost levers

Batch embedding, cache embeddings and re-embed only changed documents, pick
index type deliberately, quantize, tier hot/warm/cold storage, route cheap
queries to cheap methods, and use metadata filters to shrink the search space.

## Output format

When producing a design, return these sections so the output is reviewable and
diffable against a later design:

1. **Requirements summary** — the numbers the design is conditioned on.
2. **Component table** — for each of chunking, embedding, vector DB, retrieval,
   reranking (or "none, and why"), evaluation: the choice, the one-line
   rationale, and the monthly cost if any.
3. **Total monthly cost** — against the stated budget.
4. **Architecture diagram** — Mermaid.
5. **Config templates** — per component, copy-pasteable.
6. **Open questions / assumptions** — anything guessed rather than given,
   especially embedding model vintage (see Confidence) and any requirement not
   supplied.
7. **Evaluation plan** — the metric set and targets from R6 that will be used
   to judge this design.

When producing an evaluation, return the aggregate metric table, the failure
analysis, and a prioritized list of the one or two changes most likely to move
the weakest metric.

## Confidence and unverified claims

- **HIGH** — Internal consistency of this skill, the three bundled scripts
  compiling and running (verified by smoke test on this machine), the IR metric
  implementations (standard formulations), and the fixes in R3/R4/R5/R8, which
  are logic corrections to the tool's own stated intent.
- **MEDIUM** — The chunking strategy *selection heuristics* and the performance
  scoring weights in `chunking_optimizer.py` (0.4 boundary / 0.3 size
  consistency / 0.3 coherence). These are reasonable but arbitrary; the
  coherence weight in particular rewards the wrong thing (R8). Treat the tool's
  ranking as a shortlist for Mode C, not a verdict.
- **MEDIUM** — R1, R6, R7: resolutions drawn from the more granular of two
  internally inconsistent sources. Both sources are advisory prompt files; the
  resolution favors the one with explicit methodology.
- **LOW — the embedding and vector-DB cost figures and model rankings are
  2024-vintage and likely stale.** `text-embedding-ada-002` has been superseded
  (R2), and the broader landscape has moved on to models such as `bge-m3`,
  `Qwen3-Embedding`, `jina-embeddings-v3`, `NV-Embed-v2`, and `Voyage-3`, none
  of which the bundled benchmark covers. A web search performed during
  consolidation returned no live results, so nothing in this skill has been
  re-verified against a current leaderboard. **Re-verify embedding choice and
  all pricing against current sources before committing spend or architecture.**
  MTEB scores also overstate production performance for some models due to
  benchmark contamination; always validate on your own corpus.
- **LOW** — All Pinecone-specific configuration in the designer was
  pod-environment-era and has been generalized to `serverless`; the remaining
  cost formula ($70 base + $0.00005/vector) is from the same vintage and should
  not be quoted as current pricing.

## What changed versus the source member

Applied to the bundled copies only; nothing under `/root/.claude/skills` was
modified:

- `rag_pipeline_designer.py`: corrected three non-existent embedding model IDs;
  `text-embedding-3-large` replaces `ada-002` as the quality pick; `bge-m3`
  added for hybrid retrieval; accuracy now overrides the small-scale downgrade;
  pgvector gated on a new `existing_postgres` field; RRF replaces weighted
  fusion as the hybrid default; Pinecone config de-hardcoded from a pod
  environment; `Requirements` gained three optional fields, so existing
  requirements files still load.
- `chunking_optimizer.py`: sentence splitter rewritten (was O(n^2) and dropped
  the final sentence's punctuation); short paragraphs are now merged into the
  current chunk instead of silently deleted from the index; the coherence
  metric documented as a redundancy signal that reads opposite to intuition.
- `retrieval_evaluator.py`: unchanged; verified working.
