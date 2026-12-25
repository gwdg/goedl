from typing import Any, NamedTuple, cast

from opensearchpy import OpenSearch, helpers

from goedl import config

client = OpenSearch(
    hosts=[config.settings.opensearch_url],
)


class Hit(NamedTuple):
    doc_id: str
    checksum: str
    filename: str


def is_available() -> bool:
    return bool(client.ping())


def ingest(json_object: dict[str, Any], doc_id: str) -> str:
    response = client.index(
        index="goedl",
        id=doc_id,
        body=json_object,
        refresh=True,
    )
    return cast(str, response["_id"])


def search(query: dict[str, Any]) -> list[Hit]:
    body = {
        "query": query,
        "sort": [{"filename": "asc"}, {"checksum": "asc"}],
        "_source": ["checksum", "filename"],
    }
    hits = helpers.scan(client, query=body, index="goedl", preserve_order=True)
    return [Hit(hit["_id"], hit["_source"]["checksum"], hit["_source"]["filename"]) for hit in hits]


def delete(doc_ids: list[str]) -> None:
    actions = ({"_op_type": "delete", "_index": "goedl", "_id": doc_id} for doc_id in doc_ids)
    helpers.bulk(client, actions, refresh=True, raise_on_error=False)


def count_checksum(checksum: str) -> int:
    response = client.count(
        index="goedl",
        body={"query": {"term": {"checksum": checksum}}},
    )
    return cast(int, response["count"])
