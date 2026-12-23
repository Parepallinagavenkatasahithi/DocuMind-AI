import React, { useEffect, useRef, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import {
  Sparkles,
  Send,
  Plus,
  FileText,
  ExternalLink,
  CheckCircle2,
  AlertTriangle,
  AlertCircle,
  MessageSquare,
  ShieldCheck,
} from 'lucide-react';
import { apiRequest } from '../../services/api';
import { Conversation, Message, Citation } from '../../types';

export const AssistantPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const initialQuery = searchParams.get('query') || '';
  const autoSentRef = useRef(false);

  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [queryInput, setQueryInput] = useState(initialQuery);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState('');
  const [activeCitations, setActiveCitations] = useState<Citation[]>([]);

  const fetchConversations = async () => {
    try {
      const data = await apiRequest<Conversation[]>('/assistant/conversations');
      setConversations(data);
      return data;
    } catch {
      return [];
    }
  };

  useEffect(() => {
    fetchConversations().then((data) => {
      if (data.length > 0 && !activeConvId && !initialQuery) {
        setActiveConvId(data[0].id);
      }
    });
  }, []);

  useEffect(() => {
    if (!activeConvId) return;
    setError('');
    apiRequest<{ messages: Message[] }>(`/assistant/conversations/${activeConvId}`)
      .then((data) => {
        const loaded = data.messages || [];
        setMessages(loaded);
        const lastAsst = [...loaded].reverse().find((m) => m.role === 'ASSISTANT');
        setActiveCitations(lastAsst?.citations || []);
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : 'Failed loading conversation.');
        setActiveCitations([]);
      });
  }, [activeConvId]);

  const handleSendQuery = async (textToSend?: string) => {
    const q = (textToSend ?? queryInput).trim();
    if (!q || isSending) return;

    setIsSending(true);
    setError('');
    setQueryInput('');
    const tempId = `temp_${Date.now()}`;
    const tempUserMsg: Message = {
      id: tempId,
      conversation_id: activeConvId || '',
      role: 'USER',
      content: q,
      is_grounded: true,
      confidence_score: 1.0,
      citations: [],
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);

    try {
      const res = await apiRequest<Message>('/assistant/chat', {
        method: 'POST',
        body: JSON.stringify({ conversation_id: activeConvId, query: q }),
      });
      if (!activeConvId) {
        setActiveConvId(res.conversation_id);
        fetchConversations();
      }
      setMessages((prev) => [...prev, res]);
      setActiveCitations(res.citations || []);
    } catch (err) {
      setMessages((prev) => prev.filter((m) => m.id !== tempId));
      setQueryInput(q);
      setError(err instanceof Error ? err.message : 'Error generating AI answer.');
    } finally {
      setIsSending(false);
    }
  };

  useEffect(() => {
    if (initialQuery && !autoSentRef.current) {
      autoSentRef.current = true;
      handleSendQuery(initialQuery);
    }
  }, [initialQuery]);

  return (
    <div className="h-[calc(100vh-100px)] grid grid-cols-1 lg:grid-cols-4 gap-4 max-w-7xl mx-auto">
      <div className="hidden lg:flex flex-col bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-3">
        <button
          type="button"
          onClick={() => {
            setActiveConvId(null);
            setMessages([]);
            setActiveCitations([]);
            setError('');
          }}
          className="w-full py-2 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover flex items-center justify-center gap-1.5"
        >
          <Plus className="w-4 h-4" />
          <span>New Conversation</span>
        </button>

        <div className="text-[11px] font-semibold text-warm-muted uppercase tracking-wider px-1">
          Recent Chats
        </div>

        <div className="flex-1 overflow-y-auto space-y-1 text-xs">
          {conversations.map((conv) => (
            <button
              key={conv.id}
              type="button"
              onClick={() => setActiveConvId(conv.id)}
              className={`w-full text-left p-2.5 rounded-md truncate font-medium flex items-center gap-2 ${
                activeConvId === conv.id
                  ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive'
                  : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
              }`}
            >
              <MessageSquare className="w-3.5 h-3.5 flex-shrink-0" />
              <span className="truncate">{conv.title}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="lg:col-span-2 bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm flex flex-col justify-between h-full">
        <div className="flex justify-between items-center border-b border-warm-border pb-3 flex-shrink-0">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-terracotta" />
            <h2 className="text-sm font-bold text-warm-text">Grounded Document Assistant</h2>
          </div>
          <span className="text-[10px] bg-status-success/10 text-status-success font-semibold px-2 py-0.5 rounded border border-status-success/20 flex items-center gap-1">
            <ShieldCheck className="w-3 h-3" /> Grounding Check Active
          </span>
        </div>

        {error && (
          <div
            role="alert"
            className="mt-3 p-2.5 bg-status-danger/10 border border-status-danger/30 text-status-danger text-xs rounded-md flex items-center gap-2"
          >
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="flex-1 overflow-y-auto py-4 space-y-4 text-xs">
          {messages.length === 0 ? (
            <div className="py-12 text-center text-warm-muted space-y-2">
              <Sparkles className="w-8 h-8 text-warm-border mx-auto" />
              <p className="font-semibold text-warm-text">
                Ask DocuMind anything about your uploaded documents.
              </p>
              <p className="text-[11px]">
                Answers are grounded in indexed evidence with clickable page citations.
              </p>
            </div>
          ) : (
            messages.map((m) => (
              <div
                key={m.id}
                className={`p-4 rounded-lg space-y-2 ${
                  m.role === 'USER'
                    ? 'bg-warm-bg border border-warm-border ml-8 text-warm-text'
                    : 'bg-warm-subtle/50 border border-warm-border mr-4 text-warm-text'
                }`}
              >
                <div className="flex justify-between items-center text-[10px] font-semibold text-warm-muted">
                  <span>{m.role === 'USER' ? 'You' : 'DocuMind AI'}</span>
                  {m.role === 'ASSISTANT' &&
                    (m.is_grounded ? (
                      <span className="text-status-success flex items-center gap-1">
                        <CheckCircle2 className="w-3 h-3" /> Grounded (
                        {Math.round(m.confidence_score * 100)}%)
                      </span>
                    ) : (
                      <span className="text-status-warning flex items-center gap-1">
                        <AlertTriangle className="w-3 h-3" /> Low grounding (
                        {Math.round(m.confidence_score * 100)}%)
                      </span>
                    ))}
                </div>
                <p className="leading-relaxed whitespace-pre-wrap">{m.content}</p>
                {m.citations && m.citations.length > 0 && (
                  <div className="pt-2 border-t border-warm-border/60 flex flex-wrap gap-2">
                    {m.citations.map((c) => (
                      <button
                        key={c.id}
                        type="button"
                        onClick={() =>
                          navigate(`/app/documents/${c.document_id}?page=${c.page_number || 1}`)
                        }
                        className="px-2 py-0.5 bg-warm-surface border border-warm-border rounded text-[10px] text-olive font-semibold hover:border-olive flex items-center gap-1"
                      >
                        <FileText className="w-3 h-3" />
                        <span>
                          [{c.citation_number}] {c.document_title} (p. {c.page_number || 1})
                        </span>
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSendQuery();
          }}
          className="flex gap-2 pt-3 border-t border-warm-border flex-shrink-0"
        >
          <input
            type="text"
            aria-label="Ask a question"
            value={queryInput}
            onChange={(e) => setQueryInput(e.target.value)}
            placeholder="Ask a question about your workspace documents..."
            className="flex-1 px-3 py-2 text-xs bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
          />
          <button
            type="submit"
            disabled={isSending || !queryInput.trim()}
            className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover flex items-center gap-1.5 disabled:opacity-50"
          >
            <span>{isSending ? 'Thinking...' : 'Send'}</span>
            <Send className="w-3.5 h-3.5" />
          </button>
        </form>
      </div>

      <div className="hidden lg:flex flex-col bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-3 overflow-y-auto text-xs">
        <h3 className="font-bold text-warm-text text-xs border-b border-warm-border pb-2 flex items-center justify-between">
          <span>Sources &amp; Evidence ({activeCitations.length})</span>
          <ShieldCheck className="w-3.5 h-3.5 text-status-success" />
        </h3>
        {activeCitations.length === 0 ? (
          <p className="text-warm-muted text-[11px]">No citations retrieved for current turn.</p>
        ) : (
          activeCitations.map((cit) => (
            <div
              key={cit.id}
              className="bg-warm-bg border border-warm-border rounded-md p-3 space-y-1.5"
            >
              <div className="flex justify-between items-center text-[10px] text-warm-muted font-medium">
                <span className="font-bold text-olive">Citation [{cit.citation_number}]</span>
                <span>Page {cit.page_number || 1}</span>
              </div>
              <p className="font-semibold text-warm-text text-[11px] truncate">
                {cit.document_title}
              </p>
              <p className="text-[11px] text-warm-muted line-clamp-3 italic">"{cit.snippet}"</p>
              <button
                type="button"
                onClick={() =>
                  navigate(`/app/documents/${cit.document_id}?page=${cit.page_number || 1}`)
                }
                className="text-[10px] text-olive font-semibold hover:underline inline-flex items-center gap-1 pt-1"
              >
                <span>Open Source Page</span>
                <ExternalLink className="w-3 h-3" />
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
