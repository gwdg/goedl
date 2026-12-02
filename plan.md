# GOEDL

## CLI Features

GOEDL provides the following command-line interface (CLI) operations:

- **Ingest** – Add files and their associated metadata to the Data Catalog.
- **List** – Search and display files based on metadata attributes.
- **Stage** – Copy selected files to a specified staging directory.
- **Delete** – Remove selected files or entries from the Data Catalog.

## Architecture and Design Plan

### 1. Data Lake Storage

- Files are stored in a central data lake.
- Each file is saved using its checksum as its filename.
- Each project has its own dedicated data lake.
- Checksums are used to identify files and detect duplicate content.
- The data lake is just a folder and an OpenSearch database that links the files to json metadata.

### 2. Metadata Management with Elasticsearch

Elasticsearch is used as the metadata database.

Each file has a corresponding JSON document containing its technical information and descriptive metadata.

That file is named after the original file including file ending plus .goedl (example.json.goedl or example.txt.goedl)

### 3. Example Elasticsearch JSON Document

```json
{
    "filename": "name.txt",
    "checksum": "iasm01283472icse0",
    "last_modified": "2026-11-24",
    "metadata": {
        "genre": "horror",
        "published": 2001
    }
}
```

What users enter:
```json
{
    "genre": "horror",
    "published": 2001
}
```

### 4. Config
- TOML
- contains api key
- contains data lake path
- contains opensearch URL
- should not be modified by the user
- possibly contains number of threads in future version (see open questions)

### 5. Commands
- `goedl ingest <path>`
- `goedl list '<query>' [--size <n>]`
- `goedl stage '<query>' --target <path>`
- `goedl delete '<query>' [--dry-run] [--yes]`

### 6. Query Language

GOEDL provides a simple query language for searching and filtering metadata stored in Elasticsearch. It abstracts the Elasticsearch Query DSL and allows users to express queries directly through the CLI without requiring knowledge of Elasticsearch internals.

Queries consist of metadata keys, comparison operators and values. Nested JSON properties are supported through dot notation.

#### 6.1 Comparison Operators

| Operator | Description |
|---|---|
| `=` | Equal |
| `!=` | Not equal |
| `>` | Greater than |
| `>=` | Greater than or equal |
| `<` | Less than |
| `<=` | Less than or equal |

Comparisons are evaluated according to the metadata property's data type. Comparison of arrays is possible where the length is taken for smaller, greater, etc.

#### 6.2 Logical Operators

Multiple conditions can be combined using logical operators:

| Operator | Description |
|---|---|
| `AND` | All conditions must match |
| `OR` | At least one condition must match |
| `NOT` | Inverts a condition |

Parentheses allow grouping of conditions. Operator precedence is `NOT`, `AND`, then `OR`.

#### 6.3 Array Operations

Arrays can be queried using membership operators:

| Operator | Description |
|---|---|
| `IN` | Checks whether a value exists in an array |
| `NOT IN` | Checks whether a value does not exist in an array |

The value is placed on the left-hand side and the metadata key containing the array on the right-hand side. Membership uses any-match semantics.

#### 6.4 Values and Properties

The query language supports strings, integers, floating-point numbers, booleans, null values and arrays. Strings containing spaces or special characters must be enclosed in quotation marks.

Nested JSON properties are accessed using dot notation (e.g. `metadata.genre`).

Keys without a prefix refer to the user's metadata (`genre` is the same as `metadata.genre`). `filename`, `checksum` and `last_modified` are addressed by their own names.

#### 6.5 CLI Examples

```bash
# List all horror files
goedl list 'keyname=horror'

# List files published after 2000
goedl list 'keyname>2000'

# List files containing a specific genre
goedl list '"horror" IN keyname'

# Exclude files containing a specific genre
goedl list '"comedy" NOT IN keyname'

# Combine multiple conditions
goedl list '(keyname=horror OR keyname=thriller) AND keyname2>=2000' --size 10

# Query nested properties
goedl list 'metadata.genre=horror'

# Stage matching files
goedl stage 'keyname=horror' --target /path

# Delete matching entries
goedl delete 'keyname=comedy'
```

### 7. Ingestion Sequence

1. **Sweep** leftover `.tmp-*` files from the data lake (once per run, at startup).
2. **Read and validate the sidecar** `<filename>.goedl` (must be valid JSON containing an object). If it is missing or invalid, the file is skipped with a warning and nothing is stored. `.goedl` files are never ingested as data files.
3. **Copy + hash** the source file into a temp file inside the data lake, computing the checksum in the same read pass. Hashing is done with the SHA-256 algorithm.
4. **fsync** the temp file.
5. **Atomic rename** the temp file to `<checksum>`. If a blob with that checksum already exists, discard the temp file instead (duplicate content).
6. **fsync** the data lake directory so the rename is durable.
7. **Index** the JSON document in OpenSearch with a deterministic `_id` derived from checksum and filename (overwrites on re-ingest, so it is idempotent).

#### Failure behavior

| Interruption point | Resulting state | Recovery |
|---|---|---|
| Before step 5 | Stray temp file | Removed by sweep on next run |
| Between steps 5 and 7 | Blob without catalog entry (orphan) | Re-running ingest completes it |

### 8. Delete
   - Remove the catalog documents first, then remove the blob `<checksum>` only if no remaining document references that checksum (several documents can share one blob).
   - Order matters: if interrupted after the document delete, the result is an orphan blob (harmless, cleanable later) and never a catalog entry pointing to a missing file.
   - Show the match count and ask for confirmation (skippable with `--yes`). `--dry-run` shows the match count without deleting anything.

### 9. Stage
   - Restore the original `filename` from the catalog document, since the blob itself is named by checksum.
   - Write to a temp file in the target directory, then rename atomically, so an interrupted stage never leaves a partial file under a real name.
   - Handle name collisions in the target (same filename, different content) with a clear policy: skip, overwrite, or suffix.
   - If a blob is missing for a matched document, report an error and continue with the remaining files.

### 10. Query safety (list, stage, delete)
   - Parse and validate the whole query before sending anything to OpenSearch; a syntax error aborts the command.
   - An empty or match-all query must never run silently, especially for `delete` and `stage`; require an explicit flag or confirmation.
   - `list` is read-only. Use a stable sort order so repeated or paged listings are consistent.

### 11. Metadata Types
   - Users do not declare types. Types are taken from the JSON in the `.goedl` file: `2001` is a number, `"2001"` is a string.
   - The index is created once per project with an explicit mapping: `filename` and `checksum` as keyword, `last_modified` as date, strings in `metadata` as keyword (exact match), numbers and booleans as they are.
   - Dates in `metadata` are written as ISO strings (`"2026-11-24"`). They are treated as keyword, which still compares correctly with `>` and `<`.
   - Type conflicts (e.g. `published` is a number in one file and `"unknown"` in another) do not fail the ingest. The value is stored but not searchable, and a warning is printed.
   - A schema file for declaring types per project is not part of the first version and i do not think it would be a reasonable ask.

### 12. Open questions
   - Elastic search does not allow length operations related to arrays so we just leave that out? It was left in for now but it should probably be removed.
   - First version is sequential, then concurrent version is needed. Multithreading vs async? Async is more complex to implement and does it help vs multithreading worker pool?
   - IF choosing a multithreaded worker pool, how do we control the size of threads? Defined in the config seems most useful.
   - In ingestion, is the specified path recursively ingested or not? If not, its probably a good idea to add a flag to allow it.
   - What errors could exist, how they are handled and shown by the cli needs to still be considered.
