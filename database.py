import os
from contextlib import contextmanager

import psycopg
from pgvector.psycopg import register_vector


@contextmanager
def database():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        register_vector(conn)
        yield conn


def save_document(tenant, user, content, embedding):
    with database() as conn:
        row = conn.execute(
            """
            INSERT INTO documents
                (tenant_id, owner_id, content, embedding)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            """,
            (tenant, user, content, embedding)
        ).fetchone()

    return row[0]


def retrieve_documents(tenant, user, embedding):
    with database() as conn:
        return conn.execute(
            """
            SELECT id, content
            FROM documents
            WHERE tenant_id = %s
              AND owner_id = %s
            ORDER BY embedding <=> %s
            LIMIT 3
            """,
            (tenant, user, embedding)
        ).fetchall()
