"use client";
import { FileText, Loader2, Trash2 } from "lucide-react";
import { toast } from "sonner";
import { API_URL, api } from "@/lib/api";
import type { Document } from "@/lib/types";
import { formatBytes, formatDate } from "@/lib/utils";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
export function DocumentTable({ documents, onDeleted }: {
    documents: Document[];
    onDeleted: (id: string) => void;
}) {
    if (!documents.length)
        return <div className="rounded-xl border border-dashed p-8 text-center text-sm text-[var(--muted-foreground)]">No documents in this collection.</div>;
    return <div className="overflow-hidden rounded-xl border"><div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead className="bg-[var(--muted)] text-xs text-[var(--muted-foreground)]"><tr><th className="px-4 py-3 font-medium">Document</th><th className="px-4 py-3 font-medium">Type</th><th className="px-4 py-3 font-medium">Status</th><th className="px-4 py-3 font-medium">Size</th><th className="px-4 py-3 font-medium">Chunks</th><th className="px-4 py-3 font-medium">Uploaded</th><th className="px-4 py-3"></th></tr></thead><tbody className="divide-y">{documents.map(d => <tr key={d.id}><td className="px-4 py-3"><a className="flex items-center gap-2 font-medium hover:underline" href={`${API_URL}/documents/${d.id}/file`} target="_blank"><FileText className="h-4 w-4 text-[var(--muted-foreground)]"/><span className="max-w-[280px] truncate">{d.original_name}</span></a>{d.error_message && <div className="mt-1 max-w-sm truncate text-xs text-red-600">{d.error_message}</div>}</td><td className="px-4 py-3 text-xs font-medium uppercase text-[var(--muted-foreground)]">{d.extension.replace(".", "")}</td><td className="px-4 py-3"><Badge className={d.status === "ready" ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-700 dark:text-emerald-400" : d.status === "failed" ? "border-red-500/30 bg-red-500/10 text-red-700 dark:text-red-400" : ""}>{d.status === "processing" && <Loader2 className="mr-1 h-3 w-3 animate-spin"/>}{d.status}</Badge></td><td className="px-4 py-3 text-[var(--muted-foreground)]">{formatBytes(d.file_size)}</td><td className="px-4 py-3 text-[var(--muted-foreground)]">{d.chunk_count}</td><td className="px-4 py-3 text-[var(--muted-foreground)]">{formatDate(d.uploaded_at)}</td><td className="px-4 py-3 text-right"><Button variant="ghost" size="icon" onClick={async () => { if (!confirm(`Delete ${d.original_name}?`))
        return; try {
        await api.deleteDocument(d.id);
        onDeleted(d.id);
        toast.success("Document deleted");
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Delete failed");
    } }}><Trash2 className="h-4 w-4"/></Button></td></tr>)}</tbody></table></div></div>;
}
