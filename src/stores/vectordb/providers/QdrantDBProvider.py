import logging
import uuid
from typing import List

from qdrant_client import QdrantClient, models

from ..VectorDBEnums import DistanceMethodEnums
from ..VectorDBInterface import VectorDBInterface


class QdrantDBProvider(VectorDBInterface):
    def __init__(self, db_path: str, distance_method: str):

        self.client = None
        self.db_path = db_path
        self.distance_method = models.Distance.DOT

        if distance_method == DistanceMethodEnums.COSINE.value:
            self.distance_method = models.Distance.COSINE

        self.logger = logging.getLogger(__name__)

    def connect(self):
        self.client = QdrantClient(path=self.db_path)

    def disconnect(self):
        self.client = None

    def is_collection_existed(self, collection_name: str):
        return self.client.collection_exists(collection_name=collection_name)

    def list_all_collections(self) -> List:
        return self.client.get_collections()

    def get_collection_info(self, collection_name: str) -> dict:
        return self.client.get_collection(collection_name=collection_name)

    def delete_collection(self, collection_name: str):
        if self.is_collection_existed(collection_name):
            return self.client.delete_collection(collection_name=collection_name)

    def create_collection(
        self, collection_name: str, embedding_size: int, do_reset: bool = False
    ):

        if do_reset:
            _ = self.delete_collection(collection_name=collection_name)

        if not self.is_collection_existed(collection_name=collection_name):
            _ = self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=embedding_size, distance=self.distance_method
                ),
            )

            return True

        return False

    def insert_one(
        self,
        collection_name: str,
        text: str,
        vector: list[float],
        metadata: dict | None = None,
        record_id: str | None = None,
    ):

        if not self.is_collection_existed(collection_name):
            self.logger.error(
                f"Can't insert new record to non-existed collection {collection_name}"
            )
            return False

        try:
            self.client.upsert(
                collection_name=collection_name,
                points=[
                    models.PointStruct(
                        id=record_id,
                        vector=vector,
                        payload={"text": text, "metadata": metadata},
                    )
                ],
            )
        except Exception as e:
            self.logger.error(f"Error while inserting record: {e}")
            return False

        return True

    def insert_many(
        self,
        collection_name: str,
        texts: list[str],
        vectors: list[list[float]],
        metadata: list[dict | None] | None = None,
        record_ids: list[str | int] | None = None,
        batch_size: int = 50,
    ):
        if not self.is_collection_existed(collection_name):
            self.logger.error(
                f"Can't insert records to non-existent collection {collection_name}"
            )
            return False

        if len(texts) != len(vectors):
            self.logger.error("texts and vectors must have the same length")
            return False

        if metadata is not None and len(metadata) != len(texts):
            self.logger.error("metadata and texts must have the same length")
            return False

        if record_ids is not None and len(record_ids) != len(texts):
            self.logger.error("record_ids and texts must have the same length")
            return False

        if metadata is None:
            metadata = [None] * len(texts)

        if record_ids is None:
            record_ids = list(range(len(texts)))

        for i in range(0, len(texts), batch_size):
            batch_end = i + batch_size

            batch_points = [
                models.PointStruct(
                    id=record_ids[x],
                    vector=vectors[x],
                    payload={"text": texts[x], "metadata": metadata[x]},
                )
                for x in range(i, min(batch_end, len(texts)))
            ]

            try:
                self.client.upsert(
                    collection_name=collection_name,
                    points=batch_points,
                )
            except Exception as e:
                self.logger.error(f"Error while inserting batch: {e}")
                return False

        return True

    def search_by_vector(self, collection_name: str, vector: list, limit: int = 5):
        return self.client.query_points(
            collection_name=collection_name, query=vector, limit=limit
        )
