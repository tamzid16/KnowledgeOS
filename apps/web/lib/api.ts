import type { Collection, Conversation, ConversationDetail, DashboardStats, Document, EvaluationRun, EvaluationSummary, SearchResult, User } from "./types";
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "/backend";
export const API_DOCS_URL = process.env.NEXT_PUBLIC_API_DOCS_URL ?? "/api-docs";
export class ApiError extends Error {
    constructor(public status: number, message: string) { super(message); }
}
async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
    const response = await fetch(`${API_URL}${path}`, {
        ...init,
        credentials: "include",
        headers: { ...(init.body instanceof FormData ? {} : { "Content-Type": "application/json" }), ...init.headers },
    });
    if (!response.ok) {
        let detail = `Request failed (${response.status})`;
        try {
            detail = (await response.json()).detail ?? detail;
        }
        catch { }
        throw new ApiError(response.status, detail);
    }
    if (response.status === 204)
        return undefined as T;
    return response.json() as Promise<T>;
}
export const api = {
    me: () => request<User>("/auth/me"),
    signup: (payload: {
        email: string;
        password: string;
        display_name: string;
    }) => request<{
        user: User;
    }>("/auth/signup", { method: "POST", body: JSON.stringify(payload) }),
    login: (payload: {
        email: string;
        password: string;
    }) => request<{
        user: User;
    }>("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
    logout: () => request<void>("/auth/logout", { method: "POST" }),
    collections: () => request<Collection[]>("/collections"),
    collection: (id: string) => request<Collection>(`/collections/${id}`),
    createCollection: (payload: {
        name: string;
        description: string;
    }) => request<Collection>("/collections", { method: "POST", body: JSON.stringify(payload) }),
    updateCollection: (id: string, payload: Partial<Collection>) => request<Collection>(`/collections/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
    deleteCollection: (id: string) => request<void>(`/collections/${id}`, { method: "DELETE" }),
    documents: (collectionId: string) => request<Document[]>(`/documents/collection/${collectionId}`),
    uploadDocument: (collectionId: string, file: File) => { const body = new FormData(); body.append("file", file); return request<Document>(`/documents/collection/${collectionId}`, { method: "POST", body }); },
    deleteDocument: (id: string) => request<void>(`/documents/${id}`, { method: "DELETE" }),
    chunk: (id: string) => request<{
        id: string;
        document_id: string;
        document_name: string;
        page_number: number | null;
        chunk_index: number;
        content: string;
    }>(`/documents/chunks/${id}`),
    conversations: (collectionId?: string) => request<Conversation[]>(`/conversations${collectionId ? `?collection_id=${collectionId}` : ""}`),
    conversation: (id: string) => request<ConversationDetail>(`/conversations/${id}`),
    createConversation: (collectionId: string, title = "New conversation") => request<Conversation>("/conversations", { method: "POST", body: JSON.stringify({ collection_id: collectionId, title }) }),
    renameConversation: (id: string, title: string) => request<Conversation>(`/conversations/${id}`, { method: "PATCH", body: JSON.stringify({ title }) }),
    deleteConversation: (id: string) => request<void>(`/conversations/${id}`, { method: "DELETE" }),
    dashboard: () => request<DashboardStats>("/dashboard/stats"),
    search: (payload: {
        collection_id: string;
        query: string;
        top_k?: number;
        document_ids?: string[];
    }) => request<{
        query: string;
        rewritten_query: string;
        results: SearchResult[];
        latency_ms: number;
    }>("/search", { method: "POST", body: JSON.stringify(payload) }),
    evaluationSummary: (collectionId: string) => request<EvaluationSummary>(`/evaluation/${collectionId}/summary`),
    evaluationRuns: (collectionId: string) => request<EvaluationRun[]>(`/evaluation/${collectionId}`),
};
export async function streamChat(conversationId: string, query: string, onEvent: (event: Record<string, unknown>) => void, topK?: number) {
    const response = await fetch(`${API_URL}/chat/${conversationId}/stream`, {
        method: "POST", credentials: "include", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ query, top_k: topK }),
    });
    if (!response.ok || !response.body)
        throw new ApiError(response.status, "Unable to start chat stream");
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
        const { done, value } = await reader.read();
        if (done)
            break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() ?? "";
        for (const line of lines)
            if (line.trim())
                onEvent(JSON.parse(line));
    }
    if (buffer.trim())
        onEvent(JSON.parse(buffer));
}
export async function regenerate(messageId: string, onEvent: (event: Record<string, unknown>) => void) {
    const response = await fetch(`${API_URL}/chat/messages/${messageId}/regenerate`, { method: "POST", credentials: "include" });
    if (!response.ok || !response.body)
        throw new ApiError(response.status, "Unable to regenerate answer");
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
        const { done, value } = await reader.read();
        if (done)
            break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() ?? "";
        for (const line of lines)
            if (line.trim())
                onEvent(JSON.parse(line));
    }
}
