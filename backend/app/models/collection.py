from typing import List, Optional, TYPE_CHECKING
from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.organization import Workspace
    from app.models.document import Document
    from app.models.user import User


class Collection(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "collections"

    workspace_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    color_accent: Mapped[Optional[str]] = mapped_column(String(50), default="#6F7650", nullable=True)
    created_by_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    workspace: Mapped["Workspace"] = relationship("Workspace", back_populates="collections")
    created_by: Mapped[Optional["User"]] = relationship("User")
    documents: Mapped[List["CollectionDocument"]] = relationship(
        "CollectionDocument", back_populates="collection", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("workspace_id", "name", name="uq_workspace_collection_name"),
    )


class CollectionDocument(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "collection_documents"

    collection_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("collections.id", ondelete="CASCADE"), nullable=False, index=True
    )
    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True
    )

    collection: Mapped["Collection"] = relationship("Collection", back_populates="documents")
    document: Mapped["Document"] = relationship("Document", back_populates="collection_associations")

    __table_args__ = (
        UniqueConstraint("collection_id", "document_id", name="uq_collection_document"),
    )


class DocumentPermission(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "document_permissions"

    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    role_granted: Mapped[str] = mapped_column(String(50), default="VIEWER", nullable=False)

    __table_args__ = (
        UniqueConstraint("document_id", "user_id", name="uq_doc_user_permission"),
    )
