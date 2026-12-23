import React from 'react';
import { MessageSquare, Trash2 } from 'lucide-react';
import { Conversation } from '../../types';

interface ChatConversationListProps {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onDelete?: (id: string) => void;
}

export const ChatConversationList: React.FC<ChatConversationListProps> = ({
  conversations,
  activeId,
  onSelect,
  onDelete,
}) => (
  <div className="flex-1 overflow-y-auto space-y-1 text-xs">
    {conversations.length === 0 ? (
      <p className="text-[11px] text-warm-muted px-2 py-4">No saved conversations yet.</p>
    ) : (
      conversations.map((conv) => (
        <div
          key={conv.id}
          className={`flex items-center justify-between gap-1 rounded-md px-2 py-1.5 ${
            activeId === conv.id
              ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive'
              : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
          }`}
        >
          <button
            type="button"
            onClick={() => onSelect(conv.id)}
            className="flex-1 min-w-0 text-left flex items-center gap-2 truncate"
          >
            <MessageSquare className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
            <span className="truncate">{conv.title}</span>
          </button>
          {onDelete && (
            <button
              type="button"
              aria-label={`Delete conversation ${conv.title}`}
              onClick={() => onDelete(conv.id)}
              className="p-1 text-warm-muted hover:text-status-danger"
            >
              <Trash2 className="w-3 h-3" />
            </button>
          )}
        </div>
      ))
    )}
  </div>
);
