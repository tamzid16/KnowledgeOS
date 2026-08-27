"use client";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { MessageSquarePlus, MessageSquareText, Trash2 } from "lucide-react";
import { toast } from "sonner";
import { PageHeader } from "@/components/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { Collection, Conversation } from "@/lib/types";
import { formatDate } from "@/lib/utils";
export default function ChatIndexPage() {
    const router = useRouter();
    const [collections, setCollections] = useState<Collection[]>([]);
    const [conversations, setConversations] = useState<Conversation[]>([]);
    const [selected, setSelected] = useState("");
    useEffect(() => { void Promise.all([api.collections(), api.conversations()]).then(([c, v]) => { setCollections(c); setConversations(v); if (c[0])
        setSelected(c[0].id); }); }, []);
    async function create() { if (!selected)
        return; try {
        const c = await api.createConversation(selected);
        router.push(`/chat/${c.id}`);
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Could not create conversation");
    } }
    async function remove(id: string) { if (!confirm("Delete this conversation?"))
        return; await api.deleteConversation(id); setConversations(v => v.filter(x => x.id !== id)); }
    return <div className="mx-auto max-w-5xl"><PageHeader title="Chat" description="Ask grounded questions against a single knowledge collection." action={<div className="flex gap-2"><select className="h-10 rounded-lg border bg-[var(--card)] px-3 text-sm" value={selected} onChange={e => setSelected(e.target.value)}><option value="">Select collection</option>{collections.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select><Button onClick={() => void create()} disabled={!selected}><MessageSquarePlus className="h-4 w-4"/>New chat</Button></div>}/><Card><CardHeader><CardTitle>Conversations</CardTitle><CardDescription>Recent question threads across your collections.</CardDescription></CardHeader><CardContent>{conversations.length ? <div className="divide-y">{conversations.map(c => <div key={c.id} className="flex items-center gap-3 py-3"><button onClick={() => router.push(`/chat/${c.id}`)} className="flex min-w-0 flex-1 items-center gap-3 text-left"><div className="grid h-9 w-9 place-items-center rounded-lg bg-[var(--muted)]"><MessageSquareText className="h-4 w-4"/></div><div className="min-w-0"><div className="truncate text-sm font-medium">{c.title}</div><div className="text-xs text-[var(--muted-foreground)]">{formatDate(c.updated_at)}</div></div></button><Button variant="ghost" size="icon" onClick={() => void remove(c.id)}><Trash2 className="h-4 w-4"/></Button></div>)}</div> : <div className="rounded-xl border border-dashed p-10 text-center text-sm text-[var(--muted-foreground)]">No conversations yet.</div>}</CardContent></Card></div>;
}
