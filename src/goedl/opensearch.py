from typing import Any, cast

from opensearchpy import OpenSearch

from goedl import config

client = OpenSearch(
    hosts=[config.config.opensearch_url],
    # headers={
    #    "Authorization": f"ApiKey {config.config.api_key}"
    # },
)


def ingest_opensearch(json_object: dict[str, Any], doc_id: str) -> str:
    response = client.index(
        index="goedl",
        id=doc_id,
        body=json_object,
        refresh=True,
    )
    return cast(str, response["_id"])
