"use client";
import { FormEvent, useEffect, useState } from "react";
import { Search as SearchIcon, SlidersHorizontal } from "lucide-react";
import { toast } from "sonner";
import { SourceDialog } from "@/components/source-dialog";
import { PageHeader } from "@/components/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";
import type { Citation, Collection, SearchResult } from "@/lib/types";
export default function SearchPage() {
    const [collections, setCollections] = useState<Collection[]>([]);
    const [selected, setSelected] = useState("");
    const [results, setResults] = useState<SearchResult[]>([]);
    const [query, setQuery] = useState("");
    const [rewritten, setRewritten] = useState("");
    const [latency, setLatency] = useState<number | null>(null);
    const [loading, setLoading] = useState(false);
    const [topK, setTopK] = useState(8);
    useEffect(() => { void api.collections().then(c => { setCollections(c); const fromUrl = new URLSearchParams(window.location.search).get("collection"); setSelected(fromUrl && c.some(x => x.id === fromUrl) ? fromUrl : (c[0]?.id ?? "")); }); }, []);
    async function submit(e: FormEvent) { e.preventDefault(); if (!selected || !query.trim())
        return; setLoading(true); try {
        const r = await api.search({ collection_id: selected, query: query.trim(), top_k: topK });
        setResults(r.results);
        setRewritten(r.rewritten_query);
        setLatency(r.latency_ms);
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Search failed");
    }
    finally {
        setLoading(false);
    } }
    return <div className="mx-auto max-w-6xl"><PageHeader title="Semantic search" description="Inspect retrieval independently from generation."/><Card><CardContent className="pt-5"><form className="grid gap-3 lg:grid-cols-[220px_1fr_auto_auto]" onSubmit={submit}><select value={selected} onChange={e => setSelected(e.target.value)} className="h-10 rounded-lg border bg-[var(--card)] px-3 text-sm"><option value="">Select collection</option>{collections.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select><Input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search concepts, claims, methods, definitions…"/><label className="flex h-10 items-center gap-2 rounded-lg border px-3 text-sm"><SlidersHorizontal className="h-4 w-4"/><span>top-k</span><input className="w-10 bg-transparent text-right" type="number" min={1} max={20} value={topK} onChange={e => setTopK(Number(e.target.value))}/></label><Button disabled={loading || !selected || !query.trim()}><SearchIcon className="h-4 w-4"/>{loading ? "Searching…" : "Search"}</Button></form></CardContent></Card>{latency !== null && <div className="my-5 flex flex-wrap items-center gap-3 text-xs text-[var(--muted-foreground)]"><span>{results.length} retrieved chunks</span><span>·</span><span>{latency} ms end-to-end</span>{rewritten && rewritten !== query.trim() && <><span>·</span><span className="max-w-2xl truncate">rewritten: {rewritten}</span></>}</div>}<div className="space-y-3">{results.map((r, i) => { const citation: Citation = { ...r }; return <Card key={r.chunk_id}><CardHeader className="pb-2"><div className="flex items-start gap-3"><div className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-[var(--muted)] text-xs font-semibold">{i + 1}</div><div className="min-w-0 flex-1"><CardTitle className="truncate text-sm">{r.document_name}{r.page_number ? ` — Page ${r.page_number}` : ` — Chunk ${r.chunk_index + 1}`}</CardTitle><CardDescription>Retrieval score {r.score.toFixed(4)}</CardDescription></div><SourceDialog citation={citation} label="Inspect source"/></div></CardHeader><CardContent><p className="line-clamp-5 whitespace-pre-wrap text-sm leading-6 text-[var(--muted-foreground)]">{r.excerpt}</p></CardContent></Card>; })}</div>{latency !== null && !results.length && <div className="mt-6 rounded-xl border border-dashed p-10 text-center text-sm text-[var(--muted-foreground)]">No matching chunks were found in ready documents.</div>}</div>;
}
