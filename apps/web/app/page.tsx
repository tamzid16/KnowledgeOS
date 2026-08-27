import Link from "next/link";
import { ArrowRight, BookOpen, Database, FileSearch, Layers3, LockKeyhole, MessageSquareText, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
const features = [
    [FileSearch, "Hybrid retrieval", "Semantic vector search plus PostgreSQL full-text ranking, optional cross-encoder reranking, and duplicate suppression."],
    [MessageSquareText, "Grounded chat", "Streaming answers with conversation history, query rewriting, contextual neighboring chunks, and clickable citations."],
    [Database, "Local-first AI", "sentence-transformers + pgvector are the core. Ollama is optional, and no paid model API is required."],
    [LockKeyhole, "Isolated workspaces", "Authenticated, per-user collections with authorization checks on every document, conversation, and source lookup."],
];
export default function Home() {
    return <main className="min-h-screen">
    <header className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
      <Link href="/" className="flex items-center gap-2 font-semibold"><div className="flex h-8 w-8 items-center justify-center rounded-lg bg-zinc-900 text-white dark:bg-white dark:text-zinc-900"><Layers3 className="h-4 w-4"/></div>KnowledgeOS</Link>
      <div className="flex items-center gap-2"><Button variant="ghost" asChild><Link href="/login">Sign in</Link></Button><Button asChild><Link href="/signup">Start free <ArrowRight className="h-4 w-4"/></Link></Button></div>
    </header>
    <section className="mx-auto grid max-w-7xl gap-12 px-6 pb-20 pt-20 lg:grid-cols-[1.05fr_.95fr] lg:items-center">
      <div><div className="mb-5 inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium"><Sparkles className="h-3.5 w-3.5"/>Open-source RAG workspace</div><h1 className="max-w-3xl text-5xl font-semibold tracking-tight sm:text-6xl">Turn scattered documents into a grounded AI knowledge system.</h1><p className="mt-6 max-w-2xl text-lg leading-8 text-[var(--muted-foreground)]">Create collections, ingest PDF/DOCX/TXT/Markdown, search by meaning, and ask questions with traceable evidence down to the page and source chunk.</p><div className="mt-8 flex flex-wrap gap-3"><Button size="lg" asChild><Link href="/signup">Create workspace <ArrowRight className="h-4 w-4"/></Link></Button><Button size="lg" variant="outline" asChild><Link href="/login">Open existing workspace</Link></Button></div></div>
      <div className="rounded-3xl border bg-[var(--card)] p-4 shadow-xl"><div className="mb-3 text-[11px] font-medium uppercase tracking-wider text-[var(--muted-foreground)]">Product preview</div><div className="flex items-center gap-2 border-b pb-4 text-sm font-medium"><BookOpen className="h-4 w-4"/>Research Collection <span className="ml-auto text-xs text-[var(--muted-foreground)]">12 documents</span></div><div className="space-y-4 py-5"><div className="ml-auto max-w-[82%] rounded-2xl bg-[var(--primary)] px-4 py-3 text-sm text-[var(--primary-foreground)]">What limitations of retrieval-augmented generation appear across these papers?</div><div className="max-w-[92%] rounded-2xl border bg-[var(--background)] px-4 py-4 text-sm leading-6"><p>Across the retrieved sources, three recurring limitations are context selection errors, stale or incomplete corpora, and generation that overstates weak evidence.</p><div className="mt-4 space-y-2 text-xs"><div className="rounded-lg border p-2"><b>[1]</b> rag-survey.pdf — Page 14</div><div className="rounded-lg border p-2"><b>[2]</b> retrieval-evaluation.md — Chunk 8</div></div></div></div><div className="grid grid-cols-3 gap-2 border-t pt-4 text-center text-xs text-[var(--muted-foreground)]"><div><b className="block text-base text-[var(--foreground)]">0.87</b>relevance</div><div><b className="block text-base text-[var(--foreground)]">0.93</b>groundedness</div><div><b className="block text-base text-[var(--foreground)]">6</b>chunks</div></div></div>
    </section>
    <section className="border-y bg-[var(--muted)]/40"><div className="mx-auto grid max-w-7xl gap-4 px-6 py-16 md:grid-cols-2">{features.map(([Icon, title, body]) => { const I = Icon as typeof FileSearch; return <Card key={String(title)}><CardHeader><I className="mb-3 h-5 w-5"/><CardTitle>{String(title)}</CardTitle></CardHeader><CardContent className="text-sm leading-6 text-[var(--muted-foreground)]">{String(body)}</CardContent></Card>; })}</div></section>
    <footer className="mx-auto flex max-w-7xl flex-col gap-2 px-6 py-10 text-sm text-[var(--muted-foreground)] sm:flex-row sm:justify-between"><span>KnowledgeOS — AI Knowledge Workspace</span><span>MIT licensed · Local-first · Portfolio-ready</span></footer>
  </main>;
}
