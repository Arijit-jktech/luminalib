from sqlalchemy.orm import Session
from sqlalchemy import select
from .models import BookModel
from typing import List
import logging

logger = logging.getLogger(__name__)

class BookRepository:
    def __init__(self, session: Session):
        self.session = session

    def add_book(self, title: str, author: str, summary: str, vector: List[float]):
        logger.info("db.add_book start title=%s author=%s", title, author)

        db_book = BookModel(
            title=title,
            author=author,
            content_summary=summary,
            embedding=vector
        )
        self.session.add(db_book)
        self.session.commit()
        logger.info("db.add_book committed id=%s", getattr(db_book, "id", "-"))
        return db_book

    def semantic_search(self, query_vector: List[float], limit: int = 5):
        """
        Modified: Added this method to perform vector similarity search.
        It calculates the distance between the 'query_vector' and the 
        stored 'embedding' column in the database.
        """
        statement = (
            select(BookModel)
            .order_by(
                # '<=>' is the pgvector operator for Cosine Distance.
                # We sort by the smallest distance (highest similarity).
                BookModel.embedding.cosine_distance(query_vector)
            )
            .limit(limit)
        )
        
        # Executes the query and returns a list of BookModel objects
        logger.info("db.semantic_search start limit=%d", limit)
        results = self.session.execute(statement).scalars().all()
        logger.info("db.semantic_search found=%d", len(results))
        return results