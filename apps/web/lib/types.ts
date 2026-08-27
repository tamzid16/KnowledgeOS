export type User = {
    id: string;
    email: string;
    display_name: string;
    created_at: string;
};
export type Collection = {
    id: string;
    name: string;
    description: string;
    chunk_size: number;
    chunk_overlap: number;
    top_k: number;
    retrieval_strategy: "semantic" | "hybrid";
    reranking_enabled: boolean;
    created_at: string;
    updated_at: string;
    document_count: number;
};
export type Document = {
    id: string;
    collection_id: string;
    original_name: string;
    content_type: string;
    extension: string;
    file_size: number;
    status: "queued" | "processing" | "ready" | "failed";
    page_count: number | null;
    chunk_count: number;
    error_message: string | null;
    uploaded_at: string;
    processed_at: string | null;
};
export type Citation = {
    chunk_id: string;
    document_id: string;
    document_name: string;
    page_number: number | null;
    chunk_index: number;
    excerpt: string;
    score: number;
};
export type Message = {
    id: string;
    conversation_id: string;
    role: "user" | "assistant" | "system";
    content: string;
    citations: Citation[];
    latency_ms: number | null;
    created_at: string;
};
export type Conversation = {
    id: string;
    collection_id: string;
    user_id: string;
    title: string;
    created_at: string;
    updated_at: string;
};
export type ConversationDetail = Conversation & {
    messages: Message[];
};
export type DashboardStats = {
    total_documents: number;
    knowledge_collections: number;
    questions_asked: number;
    average_retrieval_time_ms: number;
};
export type SearchResult = {
    chunk_id: string;
    document_id: string;
    document_name: string;
    page_number: number | null;
    chunk_index: number;
    excerpt: string;
    score: number;
};
export type EvaluationSummary = {
    run_count: number;
    retrieval_relevance: number;
    answer_groundedness: number;
    response_latency_ms: number;
    retrieved_chunk_count: number;
};
export type EvaluationRun = {
    id: string;
    collection_id: string;
    query: string;
    answer: string;
    retrieval_relevance: number;
    answer_groundedness: number;
    response_latency_ms: number;
    retrieved_chunk_count: number;
    details: Record<string, unknown>;
    created_at: string;
};
