# Ingestion and Chunking

Retrieval quality is capped by what ingestion preserves. Fix parsing and chunk boundaries before touching the model.

## Ingestion pipeline

```mermaid
flowchart LR
  S[Sources] --> F[Fetch + diff]
  F --> P[Parse]
  P --> C[Clean]
  C --> K[Chunk]
  K --> M[Attach metadata]
  M --> E[Embed]
  E --> I[(Index: vectors + keywords)]
  F --> D[Delete / tombstone]
  D --> I
```

| Stage | What to get right |
|-------|-------------------|
| Fetch | Change detection by content hash or modified time; incremental runs |
| Parse | Headings, lists, tables, page numbers, reading order; OCR for scans with confidence |
| Clean | Strip navigation, footers, cookie text, repeated headers; normalize whitespace and unicode |
| Chunk | Boundaries follow structure; chunks stand alone |
| Metadata | Source id, title, section path, page, date, version, language, ACL, tenant |
| Embed | Batch; retry; record model id and version |
| Index | Upsert by deterministic id; store raw text and metadata for display and keyword search |
| Delete | Remove chunks for deleted or restricted documents; verify |

Inspect parsed output by eye for 20 documents of each type. Silent parsing errors (tables flattened, columns interleaved) are the most common cause of "the model does not know X".

## Chunking strategies

| Strategy | Good for | Weakness |
|----------|----------|----------|
| Fixed size with overlap | Quick baseline | Cuts sentences and tables |
| Recursive by separators | General prose | Ignores semantics |
| Structure-based (headings, sections, slides, clauses) | Manuals, policies, contracts | Needs reliable structure |
| Sentence window | Precise lookup | Small context; pair with expansion |
| Parent-child | Search small, return big: match on child chunks, send the parent section | Larger prompts |
| Semantic splitting | Topic shifts in long text | Extra cost; test the gain |
| Table-aware | Spreadsheets, price lists | Serialize rows with headers |
| Code-aware | Repositories | Chunk by function or class with file path |

Start with structure-based chunks of 200 to 500 tokens and small overlap, then tune by recall at k on your question set. There is no universal best size; smaller chunks raise precision and lose context, larger chunks do the opposite.

## Make chunks self-contained

Prepend context a reader would need: document title and section path (and for long documents, a one-line generated summary). Embed and index the enriched text, but display the original.

```python
def to_chunk(doc, section_path, text, page):
    header = f"{doc.title} > {' > '.join(section_path)}"
    return {
        "id": stable_id(doc.id, doc.version, section_path, text),
        "text": text,
        "embed_text": f"{header}\n{text}",
        "meta": {
            "doc_id": doc.id, "version": doc.version, "page": page,
            "section": section_path, "updated": doc.updated_at,
            "tenant": doc.tenant, "acl": doc.acl_groups, "lang": doc.lang,
        },
    }
```

## Embeddings

| Decision | Guidance |
|----------|----------|
| Model | Compare two or three on your questions; domain and language matter more than leaderboard rank |
| Dimensions | Larger can help recall; costs storage and latency; some models allow truncation |
| Normalization | Match the distance metric the model expects |
| Versioning | Store model id on every vector; re-embed everything on change |
| Multilingual | Test cross-language queries explicitly |
| Query versus document prefixes | Some models need different instructions for queries and documents; check the model card |

## Idempotency and deduplication

- Chunk id = hash of (document id, version, section, text). Upserts become safe to repeat.
- Detect near-duplicates (same policy in many files) and keep one with a link to the others, or rank by authority.
- Keep a manifest table: document id, content hash, chunk ids, indexed at, status.

## Special inputs

| Input | Approach |
|-------|----------|
| PDFs with tables | Use a layout-aware parser; verify tables on samples; store tables as rows with headers |
| Scans | OCR with confidence scores; low-confidence pages go to review |
| Slides | One chunk per slide with the title; add speaker notes |
| Spreadsheets | Serialize with headers; keep sheet and cell references |
| Email and chat | Thread-aware; keep sender, date, participants |
| Images and diagrams | Caption with a vision model, or index the surrounding text |
| Web pages | Extract main content; keep canonical URL and fetch date |

## Checks to automate

- Empty or tiny chunks (below a minimum) and giant chunks (above a maximum)
- Chunks with no metadata fields required for filtering
- Documents that produced zero chunks
- Duplicate ids and orphan chunks (document gone)
- Token counts per chunk against the embedding model's limit
- Sample round trip: query with a sentence from a chunk and confirm that chunk is retrieved
