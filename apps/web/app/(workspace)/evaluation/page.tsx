"use client";
import { useEffect, useState } from "react";
import { Clock3, DatabaseZap, Gauge, ShieldCheck } from "lucide-react";
import { PageHeader } from "@/components/page-header";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { Collection, EvaluationRun, EvaluationSummary } from "@/lib/types";
import { formatDate } from "@/lib/utils";
export default function EvaluationPage() {
    const [collections, setCollections] = useState<Collection[]>([]);
    const [selected, setSelected] = useState("");
    const [summary, setSummary] = useState<EvaluationSummary | null>(null);
    const [runs, setRuns] = useState<EvaluationRun[]>([]);
    useEffect(() => { void api.collections().then(c => { setCollections(c); if (c[0])
        setSelected(c[0].id); }); }, []);
    useEffect(() => { if (!selected)
        return; void Promise.all([api.evaluationSummary(selected), api.evaluationRuns(selected)]).then(([s, r]) => { setSummary(s); setRuns(r); }); }, [selected]);
    const metrics = summary ? [["Retrieval relevance", `${Math.round(summary.retrieval_relevance * 100)}%`, Gauge], ["Answer groundedness", `${Math.round(summary.answer_groundedness * 100)}%`, ShieldCheck], ["Response latency", `${summary.response_latency_ms} ms`, Clock3], ["Chunks / answer", summary.retrieved_chunk_count.toFixed(1), DatabaseZap]] as const : [];
    return <div className="mx-auto max-w-7xl"><PageHeader title="RAG evaluation" description="Free heuristic quality signals recorded for each generated answer." action={<select value={selected} onChange={e => setSelected(e.target.value)} className="h-10 min-w-64 rounded-lg border bg-[var(--card)] px-3 text-sm"><option value="">Select collection</option>{collections.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select>}/>{summary && <><div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">{metrics.map(([label, value, Icon]) => <Card key={label}><CardHeader className="flex-row items-center justify-between pb-2"><CardDescription className="mt-0">{label}</CardDescription><Icon className="h-4 w-4 text-[var(--muted-foreground)]"/></CardHeader><CardContent><div className="text-2xl font-semibold">{value}</div></CardContent></Card>)}</div><p className="mt-3 text-xs text-[var(--muted-foreground)]">Based on {summary.run_count} recorded answer{summary.run_count === 1 ? "" : "s"}. Relevance measures query/context token overlap; groundedness measures answer/context token support. These are transparent diagnostics, not model-graded truth scores.</p></>}<Card className="mt-6"><CardHeader><CardTitle>Recent evaluation runs</CardTitle><CardDescription>Inspect quality and latency per question.</CardDescription></CardHeader><CardContent>{runs.length ? <div className="overflow-x-auto"><table className="w-full min-w-[760px] text-left text-sm"><thead className="text-xs text-[var(--muted-foreground)]"><tr><th className="pb-3 font-medium">Question</th><th className="pb-3 font-medium">Relevance</th><th className="pb-3 font-medium">Grounded</th><th className="pb-3 font-medium">Latency</th><th className="pb-3 font-medium">Chunks</th><th className="pb-3 font-medium">When</th></tr></thead><tbody className="divide-y">{runs.map(r => <tr key={r.id}><td className="max-w-md py-3 pr-5"><div className="truncate font-medium">{r.query}</div></td><td className="py-3">{Math.round(r.retrieval_relevance * 100)}%</td><td className="py-3">{Math.round(r.answer_groundedness * 100)}%</td><td className="py-3">{r.response_latency_ms} ms</td><td className="py-3">{r.retrieved_chunk_count}</td><td className="py-3 text-[var(--muted-foreground)]">{formatDate(r.created_at)}</td></tr>)}</tbody></table></div> : <div className="rounded-xl border border-dashed p-10 text-center text-sm text-[var(--muted-foreground)]">Ask questions in chat to generate evaluation data.</div>}</CardContent></Card></div>;
}
