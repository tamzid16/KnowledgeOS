"use client";
import { useState } from "react";
import { ExternalLink } from "lucide-react";
import { Dialog, DialogContent, DialogDescription, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { API_URL, api } from "@/lib/api";
import type { Citation } from "@/lib/types";
export function SourceDialog({ citation, label }: {
    citation: Citation;
    label?: string;
}) {
    const [open, setOpen] = useState(false);
    const [content, setContent] = useState(citation.excerpt);
    const [loading, setLoading] = useState(false);
    async function change(next: boolean) { setOpen(next); if (next) {
        setLoading(true);
        try {
            const chunk = await api.chunk(citation.chunk_id);
            setContent(chunk.content);
        }
        finally {
            setLoading(false);
        }
    } }
    const page = citation.page_number ? ` — Page ${citation.page_number}` : ` — Chunk ${citation.chunk_index + 1}`;
    return <Dialog open={open} onOpenChange={change}><button onClick={() => setOpen(true)} className="rounded-md border px-2 py-1 text-left text-xs hover:bg-[var(--accent)]">{label ?? citation.document_name}{page}</button><DialogContent className="max-w-2xl"><DialogTitle>{citation.document_name}</DialogTitle><DialogDescription>{citation.page_number ? `Page ${citation.page_number}` : `Chunk ${citation.chunk_index + 1}`} · retrieval score {citation.score.toFixed(3)}</DialogDescription><div className="mt-4 max-h-[55vh] overflow-auto rounded-xl border bg-[var(--muted)]/50 p-4 text-sm leading-6 whitespace-pre-wrap">{loading ? "Loading source excerpt…" : content}</div><div className="mt-4 flex justify-end"><Button variant="outline" asChild><a href={`${API_URL}/documents/${citation.document_id}/file${citation.page_number ? `#page=${citation.page_number}` : ""}`} target="_blank" rel="noreferrer">Open source document <ExternalLink className="h-4 w-4"/></a></Button></div></DialogContent></Dialog>;
}
