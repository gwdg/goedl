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
        "published": "2001"
    }
}
```

What users enter:
```json
{
    "genre": "horror",
    "published": "2001"
}
```

### 4. Config
- TOML
- contains api key

### 5. Commands
- goedl ingest /path
- goedl list "test=true" --size 5
- goedl stage "test=true" --target /path
- goedl delete "test=true"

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

#### 6.6 Query Processing
??????
