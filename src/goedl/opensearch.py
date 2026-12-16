from typing import Any, cast

from opensearchpy import OpenSearch

client = OpenSearch(hosts=[{"host": "localhost", "port": 9200}], use_ssl=False)


def ingest_opensearch(json_object: dict[str, Any], doc_id: str) -> str:
    response = client.index(
        index="goedl",
        id=doc_id,
        body=json_object,
        refresh=True,
    )
    return cast(str, response["_id"])
