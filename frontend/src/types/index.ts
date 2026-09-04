export type WorkspaceRole = 'OWNER' | 'ADMIN' | 'EDITOR' | 'VIEWER';
export type ProcessingStatus = 'UPLOADED' | 'VALIDATING' | 'EXTRACTING' | 'PARSING' | 'STRUCTURING' | 'CHUNKING' | 'EMBEDDING' | 'INDEXING' | 'READY' | 'FAILED';
export type DocumentFileType = 'PDF' | 'DOCX' | 'TXT' | 'XLSX' | 'CSV';
export type DocumentCategory = 'HR' | 'LEGAL' | 'FINANCE' | 'ENGINEERING' | 'RESEARCH' | 'SALES' | 'OPERATIONS' | 'OTHER';

export interface User {
  id: string;
  email: string;
  full_name: string;
  avatar_url?: string;
  is_active: boolean;
  is_superuser: boolean;
  system_role: string;
  created_at: string;
}

export interface Workspace {
  id: string;
  organization_id: string;
  name: string;
  slug: string;
  description?: string;
  created_at: string;
}

export interface DocumentVersion {
  id: string;
  document_id: string;
  version_number: number;
  filename: string;
  file_size_bytes: number;
  file_hash: string;
  change_summary?: string;
  created_at: string;
}

export interface DocumentChunk {
  id: string;
  document_id: string;
  chunk_index: number;
  content: string;
  page_number?: number;
  section_title?: string;
  paragraph_index?: number;
  token_count: number;
  chunk_metadata: Record<string, any>;
}

export interface DocumentItem {
  id: string;
  workspace_id: string;
  owner_id?: string;
  title: string;
  filename: string;
  file_type: DocumentFileType;
  file_size_bytes: number;
  file_hash: string;
  status: ProcessingStatus;
  status_message?: string;
  category: DocumentCategory;
  classification_confidence: number;
  current_version_number: number;
  page_count: number;
  chunk_count: number;
  is_archived: boolean;
  created_at: string;
  updated_at: string;
  versions?: DocumentVersion[];
  chunks_preview?: DocumentChunk[];
}

export interface Collection {
  id: string;
  workspace_id: string;
  name: string;
  description?: string;
  color_accent?: string;
  document_count: number;
  created_at: string;
  documents?: DocumentItem[];
}

export interface SearchResultItem {
  chunk_id: string;
  document_id: string;
  document_title: string;
  document_type: DocumentFileType;
  snippet: string;
  page_number?: number;
  section_title?: string;
  relevance_score: number;
  matched_terms: string[];
  created_at: string;
}

export interface SearchResponse {
  query: string;
  total_results: number;
  latency_ms: number;
  results: SearchResultItem[];
}

export interface Citation {
  id: string;
  citation_number: number;
  document_id: string;
  document_title: string;
  document_type: DocumentFileType;
  page_number?: number;
  section_title?: string;
  snippet: string;
  relevance_score: number;
}

export interface Message {
  id: string;
  conversation_id: string;
  role: 'USER' | 'ASSISTANT' | 'SYSTEM';
  content: string;
  is_grounded: boolean;
  confidence_score: number;
  citations: Citation[];
  created_at: string;
}

export interface Conversation {
  id: string;
  workspace_id: string;
  user_id: string;
  title: string;
  created_at: string;
  updated_at: string;
  messages?: Message[];
}

export interface KeyPoint {
  title: string;
  description: string;
  citation?: Citation;
}

export interface SummarizeResponse {
  document_id: string;
  document_title: string;
  executive_summary: string;
  key_points: KeyPoint[];
  important_dates: any[];
  important_entities: any[];
  risks_and_obligations: string[];
  citations: Citation[];
}

export interface ExtractedField {
  field_name: string;
  value: any;
  confidence: number;
  citation?: Citation;
}

export interface ExtractResponse {
  document_id: string;
  extracted_fields: ExtractedField[];
}

export interface ClauseComparison {
  topic: string;
  doc_a_content: string;
  doc_b_content: string;
  status: 'MATCH' | 'DIFFERENCE' | 'ADDED' | 'REMOVED';
  citation_a?: Citation;
  citation_b?: Citation;
}

export interface CompareResponse {
  document_a_id: string;
  document_a_title: string;
  document_b_id: string;
  document_b_title: string;
  similarity_score: number;
  summary_of_differences: string;
  comparisons: ClauseComparison[];
}

export interface DashboardAnalytics {
  total_documents: number;
  processed_documents: number;
  processing_failures: number;
  total_storage_bytes: number;
  total_questions_asked: number;
  total_searches_performed: number;
  active_users_count: number;
  top_collections_count: number;
  average_processing_time_ms: number;
  retrieval_latency_ms: number;
  ai_response_latency_ms: number;
  citation_coverage_rate: number;
  grounding_validation_rate: number;
  category_breakdown: { category: string; count: number; storage_bytes: number }[];
  file_type_breakdown: Record<string, number>;
}

export interface AuditLog {
  id: string;
  action: string;
  resource_type: string;
  resource_id?: string;
  ip_address?: string;
  details: Record<string, any>;
  created_at: string;
}

export interface WorkspaceMember {
  id: string;
  workspace_id: string;
  user_id: string;
  role: WorkspaceRole;
  created_at: string;
  user?: User;
}
