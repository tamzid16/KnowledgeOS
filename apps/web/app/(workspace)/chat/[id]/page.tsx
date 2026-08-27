"use client";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import { Check, Copy, Loader2, MessageSquarePlus, MoreHorizontal, RefreshCw, Send, Trash2 } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { toast } from "sonner";
import { SourceDialog } from "@/components/source-dialog";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { api, regenerate, streamChat } from "@/lib/api";
import type { Citation, Conversation, ConversationDetail, Message } from "@/lib/types";
function MessageView({ message, onRegenerate }: {
    message: Message;
    onRegenerate: (id: string) => void;
}) {
    const [copied, setCopied] = useState(false);
    const isUser = message.role === "user";
    return <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}><div className={isUser ? "max-w-[85%] rounded-2xl bg-[var(--primary)] px-4 py-3 text-sm text-[var(--primary-foreground)]" : "w-full max-w-3xl"}>{isUser ? message.content : <><div className="prose max-w-none text-sm"><ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown></div>{message.citations?.length > 0 && <div className="mt-4 flex flex-wrap gap-2">{message.citations.map((c, i) => <SourceDialog key={c.chunk_id} citation={c} label={`[${i + 1}] ${c.document_name}`}/>)}</div>}<div className="mt-3 flex items-center gap-1 text-[var(--muted-foreground)]"><Button variant="ghost" size="sm" onClick={async () => { await navigator.clipboard.writeText(message.content); setCopied(true); setTimeout(() => setCopied(false), 1200); }}>{copied ? <Check className="h-3.5 w-3.5"/> : <Copy className="h-3.5 w-3.5"/>}{copied ? "Copied" : "Copy"}</Button>{message.id && !message.id.startsWith("temp-") && <Button variant="ghost" size="sm" onClick={() => onRegenerate(message.id)}><RefreshCw className="h-3.5 w-3.5"/>Regenerate</Button>}{message.latency_ms && <span className="ml-2 text-xs">{message.latency_ms} ms</span>}</div></>}</div></div>;
}
export default function ConversationPage() {
    const { id } = useParams<{
        id: string;
    }>();
    const router = useRouter();
    const [conversation, setConversation] = useState<ConversationDetail | null>(null);
    const [list, setList] = useState<Conversation[]>([]);
    const [sending, setSending] = useState(false);
    const [query, setQuery] = useState("");
    const bottom = useRef<HTMLDivElement>(null);
    const load = useCallback(async () => { const current = await api.conversation(id); setConversation(current); setList(await api.conversations(current.collection_id)); }, [id]);
    useEffect(() => { void load(); }, [load]);
    useEffect(() => { bottom.current?.scrollIntoView({ behavior: "smooth" }); }, [conversation?.messages, sending]);
    function consume(event: Record<string, unknown>, tempId: string) { setConversation(prev => { if (!prev)
        return prev; const messages = [...prev.messages]; const index = messages.findIndex(m => m.id === tempId); if (index < 0)
        return prev; const msg = { ...messages[index] }; if (event.type === "sources")
        msg.citations = (event.citations as Citation[]) ?? []; if (event.type === "token")
        msg.content += String(event.content ?? ""); if (event.type === "done") {
        msg.id = String(event.message_id);
        msg.latency_ms = Number(event.latency_ms ?? 0);
    } messages[index] = msg; return { ...prev, messages }; }); if (event.type === "error")
        toast.error(String(event.detail ?? "Generation failed")); }
    async function send(e: FormEvent) { e.preventDefault(); const text = query.trim(); if (!text || sending || !conversation)
        return; setQuery(""); setSending(true); const now = new Date().toISOString(); const userMsg: Message = { id: `temp-user-${Date.now()}`, conversation_id: id, role: "user", content: text, citations: [], latency_ms: null, created_at: now }; const tempId = `temp-assistant-${Date.now()}`; const assistant: Message = { id: tempId, conversation_id: id, role: "assistant", content: "", citations: [], latency_ms: null, created_at: now }; setConversation({ ...conversation, messages: [...conversation.messages, userMsg, assistant] }); try {
        await streamChat(id, text, event => consume(event, tempId));
        await load();
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Chat failed");
    }
    finally {
        setSending(false);
    } }
    async function regen(messageId: string) { if (sending)
        return; setSending(true); const tempId = `temp-regen-${Date.now()}`; setConversation(prev => { if (!prev)
        return prev; return { ...prev, messages: prev.messages.map(m => m.id === messageId ? { ...m, id: tempId, content: "", citations: [], latency_ms: null } : m) }; }); try {
        await regenerate(messageId, event => consume(event, tempId));
        await load();
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Regeneration failed");
        await load();
    }
    finally {
        setSending(false);
    } }
    async function create() { if (!conversation)
        return; const c = await api.createConversation(conversation.collection_id); router.push(`/chat/${c.id}`); }
    async function rename() { if (!conversation)
        return; const title = prompt("Conversation title", conversation.title)?.trim(); if (!title)
        return; await api.renameConversation(id, title); await load(); }
    async function remove() { if (!confirm("Delete this conversation?"))
        return; await api.deleteConversation(id); router.push("/chat"); }
    if (!conversation)
        return <div className="text-sm text-[var(--muted-foreground)]">Loading conversation…</div>;
    return <div className="mx-auto grid max-w-7xl gap-5 xl:grid-cols-[260px_1fr]"><aside className="hidden rounded-2xl border bg-[var(--card)] xl:block"><div className="flex items-center justify-between border-b p-3"><span className="text-sm font-semibold">Conversations</span><Button variant="ghost" size="icon" onClick={() => void create()}><MessageSquarePlus className="h-4 w-4"/></Button></div><div className="max-h-[70vh] overflow-auto p-2">{list.map(c => <Link href={`/chat/${c.id}`} key={c.id} className={`mb-1 block truncate rounded-lg px-3 py-2 text-sm ${c.id === id ? "bg-[var(--accent)] font-medium" : "text-[var(--muted-foreground)] hover:bg-[var(--accent)]"}`}>{c.title}</Link>)}</div></aside><section className="flex min-h-[calc(100vh-8rem)] flex-col overflow-hidden rounded-2xl border bg-[var(--card)]"><div className="flex items-center gap-3 border-b px-4 py-3"><div className="min-w-0 flex-1"><h1 className="truncate text-sm font-semibold">{conversation.title}</h1><p className="text-xs text-[var(--muted-foreground)]">Grounded answers with source attribution</p></div><Button variant="ghost" size="sm" onClick={() => void rename()}><MoreHorizontal className="h-4 w-4"/>Rename</Button><Button variant="ghost" size="icon" onClick={() => void remove()}><Trash2 className="h-4 w-4"/></Button></div><div className="flex-1 space-y-7 overflow-y-auto p-5 sm:p-7">{conversation.messages.length ? conversation.messages.map(m => <MessageView key={m.id} message={m} onRegenerate={id => void regen(id)}/>) : <div className="grid h-full min-h-80 place-items-center text-center"><div><h2 className="font-semibold">Ask this collection anything</h2><p className="mt-1 max-w-md text-sm text-[var(--muted-foreground)]">KnowledgeOS retrieves, reranks, expands context, and shows the evidence used for every answer.</p></div></div>}{sending && conversation.messages.at(-1)?.content === "" && <div className="flex items-center gap-2 text-sm text-[var(--muted-foreground)]"><Loader2 className="h-4 w-4 animate-spin"/>Retrieving and generating…</div>}<div ref={bottom}/></div><form onSubmit={send} className="border-t p-4"><div className="relative"><Textarea value={query} onChange={e => setQuery(e.target.value)} onKeyDown={e => { if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        e.currentTarget.form?.requestSubmit();
    } }} placeholder="Ask a question about your documents…" className="min-h-24 pr-14"/><Button type="submit" size="icon" disabled={sending || !query.trim()} className="absolute bottom-3 right-3"><Send className="h-4 w-4"/></Button></div><p className="mt-2 text-center text-[11px] text-[var(--muted-foreground)]">Answers are constrained to retrieved collection context. Verify critical claims against the cited source.</p></form></section></div>;
}
