import asyncio
import os
import sys

# Ensure backend path is on PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal, init_db
from app.core.security import hash_password
from app.models.organization import Organization, Workspace, WorkspaceMember, WorkspaceRole
from app.models.user import User
from app.models.document import Document, DocumentCategory, DocumentFileType, DocumentVersion, ProcessingStatus
from app.models.collection import Collection, CollectionDocument
from app.ingestion.parsers.factory import DocumentParserFactory
from app.ingestion.chunking.structural_chunker import StructuralChunker
from app.retrieval.embeddings.provider import get_embedding_provider
from app.models.document import DocumentChunk, DocumentEmbedding


async def seed():
    print("Initializing Database Schemas...")
    await init_db()

    async with AsyncSessionLocal() as db:
        # Check if demo user exists
        from sqlalchemy import select
        res = await db.execute(select(User).where(User.email == "demo@documind.ai"))
        if res.scalar_one_or_none():
            print("Database already seeded. Skipping.")
            return

        print("Creating Seed User & Organization...")
        user = User(
            email="demo@documind.ai",
            hashed_password=hash_password("password123"),
            full_name="Sarah Connor",
        )
        db.add(user)
        await db.flush()

        org = Organization(name="Acme Corporation", slug="acme-corp")
        db.add(org)
        await db.flush()

        ws = Workspace(
            organization_id=org.id,
            name="Enterprise Document Intelligence",
            slug="enterprise-doc-intel",
            description="Primary workspace for legal, HR, and financial intelligence"
        )
        db.add(ws)
        await db.flush()

        member = WorkspaceMember(
            workspace_id=ws.id,
            user_id=user.id,
            role=WorkspaceRole.OWNER
        )
        db.add(member)
        await db.flush()

        # Seed Collections
        col_hr = Collection(workspace_id=ws.id, name="Human Resources", description="HR policies and handbooks", created_by_id=user.id)
        col_legal = Collection(workspace_id=ws.id, name="Legal & Contracts", description="Master agreements and SLAs", created_by_id=user.id)
        db.add_all([col_hr, col_legal])
        await db.flush()

        # Seed Sample Documents
        sample_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sample_data"))
        samples = [
            ("employee_handbook.txt", "Employee Handbook 2026", DocumentFileType.TXT, DocumentCategory.HR, col_hr),
            ("service_level_agreement.txt", "CloudScale Master SLA", DocumentFileType.TXT, DocumentCategory.LEGAL, col_legal),
            ("quarterly_financial_report.csv", "Q1-Q2 Financial Report", DocumentFileType.CSV, DocumentCategory.FINANCE, col_legal),
        ]

        emb_provider = get_embedding_provider()

        for filename, title, file_type, category, collection_obj in samples:
            filepath = os.path.join(sample_dir, filename)
            if not os.path.exists(filepath):
                continue

            file_size = os.path.getsize(filepath)
            doc = Document(
                workspace_id=ws.id,
                owner_id=user.id,
                title=title,
                filename=filename,
                file_path=filepath,
                file_type=file_type,
                file_size_bytes=file_size,
                file_hash="hash_" + filename,
                status=ProcessingStatus.READY,
                category=category,
                page_count=1,
            )
            db.add(doc)
            await db.flush()

            ver = DocumentVersion(
                document_id=doc.id,
                version_number=1,
                filename=filename,
                file_path=filepath,
                file_hash="hash_" + filename,
                file_size_bytes=file_size,
                uploaded_by_id=user.id,
                change_summary="Seed document",
            )
            db.add(ver)

            # Associate collection
            assoc = CollectionDocument(collection_id=collection_obj.id, document_id=doc.id)
            db.add(assoc)

            # Parse & Chunk
            parser = DocumentParserFactory.get_parser(file_type)
            parsed = parser.parse(filepath)
            chunker = StructuralChunker(target_chunk_size=400, overlap=50)
            chunks = chunker.chunk_document(parsed)
            doc.chunk_count = len(chunks)

            for c in chunks:
                chk_rec = DocumentChunk(
                    document_id=doc.id,
                    chunk_index=c.chunk_index,
                    content=c.content,
                    page_number=c.page_number,
                    section_title=c.section_title,
                    paragraph_index=c.paragraph_index,
                    token_count=c.token_count,
                    chunk_metadata=c.metadata,
                )
                db.add(chk_rec)
                await db.flush()

                vec = emb_provider.embed_text(c.content)
                emb_rec = DocumentEmbedding(
                    chunk_id=chk_rec.id,
                    provider="mock",
                    dimensions=len(vec),
                    vector_data={"vector": vec},
                )
                db.add(emb_rec)

        await db.commit()
        print("Database Seeded Successfully!")
        print("Demo User: demo@documind.ai / password123")


if __name__ == "__main__":
    asyncio.run(seed())
