from typing import Any, cast

from opensearchpy import OpenSearch, helpers

from goedl import config

client = OpenSearch(
    hosts=[config.config.opensearch_url],
)


def ingest_opensearch(json_object: dict[str, Any], doc_id: str) -> str:
    response = client.index(
        index="goedl",
        id=doc_id,
        body=json_object,
        refresh=True,
    )
    return cast(str, response["_id"])


def search_opensearch(query: dict[str, Any]) -> list[tuple[str, str]]:
    body = {
        "query": query,
        "sort": [{"filename": "asc"}, {"checksum": "asc"}],
        "_source": ["checksum", "filename"],
    }
    hits = helpers.scan(client, query=body, index="goedl", preserve_order=True)
    return [(hit["_source"]["checksum"], hit["_source"]["filename"]) for hit in hits]
