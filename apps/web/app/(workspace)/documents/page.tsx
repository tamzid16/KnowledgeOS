"use client";
import { ChangeEvent, useEffect, useState } from "react";
import { FileUp } from "lucide-react";
import { toast } from "sonner";
import { DocumentTable } from "@/components/document-table";
import { PageHeader } from "@/components/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { Collection, Document } from "@/lib/types";
export default function DocumentsPage() {
    const [collections, setCollections] = useState<Collection[]>([]);
    const [selected, setSelected] = useState("");
    const [docs, setDocs] = useState<Document[]>([]);
    const [uploading, setUploading] = useState(false);
    useEffect(() => { void api.collections().then(items => { setCollections(items); if (items[0])
        setSelected(items[0].id); }); }, []);
    useEffect(() => { if (selected)
        void api.documents(selected).then(setDocs); }, [selected]);
    useEffect(() => { if (!selected || !docs.some(d => d.status === "queued" || d.status === "processing"))
        return; const timer = setInterval(() => void api.documents(selected).then(setDocs), 2500); return () => clearInterval(timer); }, [selected, docs]);
    async function upload(e: ChangeEvent<HTMLInputElement>) { const files = Array.from(e.target.files ?? []); if (!selected || !files.length)
        return; setUploading(true); try {
        for (const f of files)
            await api.uploadDocument(selected, f);
        setDocs(await api.documents(selected));
        toast.success("Documents queued for processing");
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Upload failed");
    }
    finally {
        setUploading(false);
        e.target.value = "";
    } }
    return <div className="mx-auto max-w-7xl"><PageHeader title="Documents" description="Upload and monitor files across your knowledge collections." action={selected ? <label><input className="hidden" type="file" multiple accept=".pdf,.docx,.txt,.md,.markdown" disabled={uploading} onChange={upload}/><Button asChild disabled={uploading}><span><FileUp className="h-4 w-4"/>{uploading ? "Uploading…" : "Upload documents"}</span></Button></label> : undefined}/><Card><CardHeader><div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between"><CardTitle>Document library</CardTitle><select value={selected} onChange={e => setSelected(e.target.value)} className="h-10 min-w-64 rounded-lg border bg-[var(--card)] px-3 text-sm"><option value="">Select collection</option>{collections.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select></div></CardHeader><CardContent>{selected ? <DocumentTable documents={docs} onDeleted={id => setDocs(v => v.filter(d => d.id !== id))}/> : <div className="rounded-xl border border-dashed p-10 text-center text-sm text-[var(--muted-foreground)]">Create a collection before uploading documents.</div>}</CardContent></Card></div>;
}
