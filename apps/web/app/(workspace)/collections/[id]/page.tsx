"use client";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { ChangeEvent, FormEvent, useCallback, useEffect, useState } from "react";
import { FileUp, MessageSquareText, Save, Search, SlidersHorizontal } from "lucide-react";
import { toast } from "sonner";
import { DocumentTable } from "@/components/document-table";
import { PageHeader } from "@/components/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { api } from "@/lib/api";
import type { Collection, Document } from "@/lib/types";
export default function CollectionDetailPage() {
    const params = useParams<{
        id: string;
    }>();
    const router = useRouter();
    const id = params.id;
    const [collection, setCollection] = useState<Collection | null>(null);
    const [docs, setDocs] = useState<Document[]>([]);
    const [uploading, setUploading] = useState(false);
    const load = useCallback(async () => { const [c, d] = await Promise.all([api.collection(id), api.documents(id)]); setCollection(c); setDocs(d); }, [id]);
    useEffect(() => { void load(); }, [load]);
    useEffect(() => { if (!docs.some(d => d.status === "queued" || d.status === "processing"))
        return; const t = setInterval(() => void api.documents(id).then(setDocs), 2500); return () => clearInterval(t); }, [docs, id]);
    async function upload(e: ChangeEvent<HTMLInputElement>) { const files = Array.from(e.target.files ?? []); if (!files.length)
        return; setUploading(true); try {
        for (const file of files) {
            await api.uploadDocument(id, file);
        }
        toast.success(`${files.length} document${files.length > 1 ? "s" : ""} queued for processing`);
        await load();
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Upload failed");
    }
    finally {
        setUploading(false);
        e.target.value = "";
    } }
    async function save(e: FormEvent<HTMLFormElement>) { e.preventDefault(); if (!collection)
        return; const d = new FormData(e.currentTarget); try {
        const updated = await api.updateCollection(id, { name: String(d.get("name")), description: String(d.get("description")), chunk_size: Number(d.get("chunk_size")), chunk_overlap: Number(d.get("chunk_overlap")), top_k: Number(d.get("top_k")), retrieval_strategy: String(d.get("retrieval_strategy")) as Collection["retrieval_strategy"], reranking_enabled: d.get("reranking_enabled") === "on" });
        setCollection(updated);
        toast.success("Collection settings saved");
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Save failed");
    } }
    async function newChat() { try {
        const convo = await api.createConversation(id);
        router.push(`/chat/${convo.id}`);
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Could not start chat");
    } }
    if (!collection)
        return <div className="text-sm text-[var(--muted-foreground)]">Loading collection…</div>;
    return <div className="mx-auto max-w-7xl"><PageHeader title={collection.name} description={collection.description || "Knowledge collection"} action={<div className="flex gap-2"><Button variant="outline" asChild><Link href={`/search?collection=${id}`}><Search className="h-4 w-4"/>Search</Link></Button><Button onClick={() => void newChat()}><MessageSquareText className="h-4 w-4"/>Ask collection</Button></div>}/><div className="grid gap-6 xl:grid-cols-[1.5fr_.5fr]"><Card><CardHeader className="flex-row items-start justify-between gap-4"><div><CardTitle>Documents</CardTitle><CardDescription>{docs.length} files · {docs.filter(d => d.status === "ready").length} ready for retrieval</CardDescription></div><label><input className="hidden" type="file" multiple accept=".pdf,.docx,.txt,.md,.markdown" disabled={uploading} onChange={upload}/><Button asChild disabled={uploading}><span><FileUp className="h-4 w-4"/>{uploading ? "Uploading…" : "Upload"}</span></Button></label></CardHeader><CardContent><DocumentTable documents={docs} onDeleted={docId => setDocs(v => v.filter(d => d.id !== docId))}/></CardContent></Card><Card><CardHeader><CardTitle className="flex items-center gap-2"><SlidersHorizontal className="h-4 w-4"/>RAG settings</CardTitle><CardDescription>New chunk settings apply when future documents are processed.</CardDescription></CardHeader><CardContent><form className="space-y-4" onSubmit={save}><label className="block text-sm font-medium">Name<Input name="name" defaultValue={collection.name} className="mt-1.5"/></label><label className="block text-sm font-medium">Description<Textarea name="description" defaultValue={collection.description} className="mt-1.5"/></label><div className="grid grid-cols-2 gap-3"><label className="block text-sm font-medium">Chunk size<Input name="chunk_size" type="number" min={300} max={2400} defaultValue={collection.chunk_size} className="mt-1.5"/></label><label className="block text-sm font-medium">Overlap<Input name="chunk_overlap" type="number" min={0} max={600} defaultValue={collection.chunk_overlap} className="mt-1.5"/></label></div><label className="block text-sm font-medium">Top-k<Input name="top_k" type="number" min={1} max={20} defaultValue={collection.top_k} className="mt-1.5"/></label><label className="block text-sm font-medium">Retrieval<select name="retrieval_strategy" defaultValue={collection.retrieval_strategy} className="mt-1.5 h-10 w-full rounded-lg border bg-[var(--card)] px-3 text-sm"><option value="hybrid">Hybrid</option><option value="semantic">Semantic only</option></select></label><label className="flex items-center gap-2 text-sm font-medium"><input name="reranking_enabled" type="checkbox" defaultChecked={collection.reranking_enabled} className="h-4 w-4"/>Cross-encoder reranking</label><Button className="w-full"><Save className="h-4 w-4"/>Save settings</Button></form></CardContent></Card></div></div>;
}
