import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Document, DocumentStatus, User


def _table_columns(sync_conn: object, table: str) -> set[str]:
    return {col["name"] for col in inspect(sync_conn).get_columns(table)}


@pytest.mark.asyncio
async def test_users_table_has_expected_columns(db_session: AsyncSession) -> None:
    connection = await db_session.connection()
    columns = await connection.run_sync(_table_columns, "users")

    assert columns >= {"id", "email", "hashed_password", "created_at"}


@pytest.mark.asyncio
async def test_documents_table_has_expected_columns(db_session: AsyncSession) -> None:
    connection = await db_session.connection()
    columns = await connection.run_sync(_table_columns, "documents")

    assert columns >= {
        "id",
        "owner_id",
        "filename",
        "storage_path",
        "status",
        "created_at",
    }


@pytest.mark.asyncio
async def test_vector_extension_is_enabled(db_session: AsyncSession) -> None:
    result = await db_session.execute(
        text("SELECT 1 FROM pg_extension WHERE extname = 'vector'")
    )

    assert result.scalar_one_or_none() == 1


@pytest.mark.asyncio
async def test_insert_user_and_linked_document(db_session: AsyncSession) -> None:
    user = User(email="owner@example.com", hashed_password="hashed")
    db_session.add(user)
    await db_session.flush()

    document = Document(
        owner_id=user.id,
        filename="contract.pdf",
        storage_path="/documents/contract.pdf",
    )
    db_session.add(document)
    await db_session.flush()

    fetched = await db_session.get(Document, document.id)
    assert fetched is not None
    assert fetched.owner_id == user.id
    assert fetched.status == DocumentStatus.PENDING


@pytest.mark.asyncio
async def test_duplicate_email_is_rejected(db_session: AsyncSession) -> None:
    db_session.add(User(email="dup@example.com", hashed_password="a"))
    await db_session.flush()

    db_session.add(User(email="dup@example.com", hashed_password="b"))
    with pytest.raises(IntegrityError):
        await db_session.flush()
