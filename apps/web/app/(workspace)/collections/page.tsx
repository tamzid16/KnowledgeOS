"use client";
import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { BookOpen, Plus, Trash2 } from "lucide-react";
import { toast } from "sonner";
import { PageHeader } from "@/components/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { api } from "@/lib/api";
import type { Collection } from "@/lib/types";
import { formatDate } from "@/lib/utils";
export default function CollectionsPage() {
    const [items, setItems] = useState<Collection[]>([]);
    const [open, setOpen] = useState(false);
    const [loading, setLoading] = useState(true);
    const load = () => api.collections().then(setItems).finally(() => setLoading(false));
    useEffect(() => { void load(); }, []);
    async function create(e: FormEvent<HTMLFormElement>) { e.preventDefault(); const d = new FormData(e.currentTarget); try {
        await api.createCollection({ name: String(d.get("name")), description: String(d.get("description")) });
        toast.success("Collection created");
        setOpen(false);
        void load();
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Unable to create collection");
    } }
    async function remove(id: string, name: string) { if (!confirm(`Delete “${name}” and all of its documents and conversations?`))
        return; try {
        await api.deleteCollection(id);
        setItems(v => v.filter(x => x.id !== id));
        toast.success("Collection deleted");
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Delete failed");
    } }
    return <div className="mx-auto max-w-7xl"><PageHeader title="Collections" description="Organize documents into isolated retrieval contexts." action={<Dialog open={open} onOpenChange={setOpen}><DialogTrigger asChild><Button><Plus className="h-4 w-4"/>New collection</Button></DialogTrigger><DialogContent><DialogTitle>Create collection</DialogTitle><DialogDescription>RAG settings can be customized after creation.</DialogDescription><form className="mt-5 space-y-4" onSubmit={create}><label className="block text-sm font-medium">Name<Input name="name" required maxLength={120} className="mt-1.5" placeholder="Research library"/></label><label className="block text-sm font-medium">Description<Textarea name="description" className="mt-1.5" placeholder="Papers, notes, and internal references…"/></label><div className="flex justify-end"><Button>Create collection</Button></div></form></DialogContent></Dialog>}/>{loading ? <div className="text-sm text-[var(--muted-foreground)]">Loading collections…</div> : items.length ? <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{items.map(c => <Card key={c.id} className="group"><CardHeader><div className="flex items-start gap-3"><div className="grid h-10 w-10 place-items-center rounded-xl bg-[var(--muted)]"><BookOpen className="h-4 w-4"/></div><div className="min-w-0 flex-1"><CardTitle className="truncate">{c.name}</CardTitle><CardDescription>{c.document_count} documents · updated {formatDate(c.updated_at)}</CardDescription></div><Button variant="ghost" size="icon" aria-label="Delete collection" onClick={() => void remove(c.id, c.name)}><Trash2 className="h-4 w-4"/></Button></div></CardHeader><CardContent><p className="min-h-10 text-sm leading-5 text-[var(--muted-foreground)]">{c.description || "No description yet."}</p><div className="mt-5 flex items-center justify-between"><span className="text-xs text-[var(--muted-foreground)]">{c.retrieval_strategy} · top {c.top_k}</span><Button variant="outline" size="sm" asChild><Link href={`/collections/${c.id}`}>Open</Link></Button></div></CardContent></Card>)}</div> : <div className="rounded-2xl border border-dashed p-12 text-center"><BookOpen className="mx-auto h-8 w-8 text-[var(--muted-foreground)]"/><h2 className="mt-4 font-medium">No collections</h2><p className="mt-1 text-sm text-[var(--muted-foreground)]">Create a collection, then add PDF, DOCX, TXT, or Markdown files.</p></div>}</div>;
}
