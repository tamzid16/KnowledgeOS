"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { BarChart3, BookOpen, ChevronRight, FileText, Layers3, LogOut, Menu, MessageSquareText, Moon, Search, Settings, Sun, X } from "lucide-react";
import { useTheme } from "next-themes";
import { useAuth } from "@/components/auth-provider";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";
const nav = [
    ["/dashboard", "Overview", BarChart3], ["/collections", "Collections", BookOpen], ["/documents", "Documents", FileText], ["/chat", "Chat", MessageSquareText], ["/search", "Semantic search", Search], ["/evaluation", "Evaluation", BarChart3], ["/settings", "Settings", Settings],
] as const;
export function AppShell({ children }: {
    children: React.ReactNode;
}) {
    const { user, loading, logout } = useAuth();
    const router = useRouter();
    const pathname = usePathname();
    const [mobile, setMobile] = useState(false);
    const { theme, setTheme } = useTheme();
    useEffect(() => { if (!loading && !user)
        router.replace("/login"); }, [loading, user, router]);
    useEffect(() => { const handler = (event: KeyboardEvent) => { if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        router.push("/search");
    } }; window.addEventListener("keydown", handler); return () => window.removeEventListener("keydown", handler); }, [router]);
    if (loading || !user)
        return <div className="grid min-h-screen place-items-center"><div className="w-72 space-y-3"><Skeleton className="h-10"/><Skeleton className="h-28"/><Skeleton className="h-28"/></div></div>;
    const sidebar = <><div className="flex h-16 items-center gap-2 border-b px-5 font-semibold"><div className="grid h-8 w-8 place-items-center rounded-lg bg-[var(--primary)] text-[var(--primary-foreground)]"><Layers3 className="h-4 w-4"/></div>KnowledgeOS</div><nav className="flex-1 space-y-1 p-3">{nav.map(([href, label, Icon]) => <Link key={href} href={href} onClick={() => setMobile(false)} className={cn("flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-[var(--muted-foreground)] hover:bg-[var(--accent)] hover:text-[var(--foreground)]", pathname === href || pathname.startsWith(`${href}/`) ? "bg-[var(--accent)] font-medium text-[var(--foreground)]" : "")}><Icon className="h-4 w-4"/>{label}<ChevronRight className="ml-auto h-3.5 w-3.5 opacity-30"/></Link>)}</nav><div className="border-t p-3"><div className="mb-2 px-3 py-2"><div className="truncate text-sm font-medium">{user.display_name}</div><div className="truncate text-xs text-[var(--muted-foreground)]">{user.email}</div></div><Button variant="ghost" className="w-full justify-start" onClick={async () => { await logout(); router.replace("/login"); }}><LogOut className="h-4 w-4"/>Log out</Button></div></>;
    return <div className="min-h-screen lg:grid lg:grid-cols-[248px_1fr]"><aside className="fixed inset-y-0 left-0 z-40 hidden w-[248px] flex-col border-r bg-[var(--card)] lg:flex">{sidebar}</aside>{mobile && <div className="fixed inset-0 z-50 lg:hidden"><button className="absolute inset-0 bg-black/40" onClick={() => setMobile(false)}/><aside className="relative flex h-full w-[280px] flex-col bg-[var(--card)] shadow-xl"><button className="absolute right-3 top-4 p-2" onClick={() => setMobile(false)}><X className="h-4 w-4"/></button>{sidebar}</aside></div>}<div className="lg:col-start-2"><header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b bg-[var(--background)]/90 px-4 backdrop-blur sm:px-6"><Button variant="ghost" size="icon" className="lg:hidden" onClick={() => setMobile(true)}><Menu className="h-5 w-5"/></Button><Link href="/search" className="flex h-9 max-w-md flex-1 items-center gap-2 rounded-lg border bg-[var(--card)] px-3 text-sm text-[var(--muted-foreground)]"><Search className="h-4 w-4"/>Search your knowledge <span className="ml-auto hidden rounded border px-1.5 py-0.5 text-[10px] sm:inline">⌘K</span></Link><Button variant="ghost" size="icon" aria-label="Toggle theme" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>{theme === "dark" ? <Sun className="h-4 w-4"/> : <Moon className="h-4 w-4"/>}</Button></header><main className="p-4 sm:p-6 lg:p-8">{children}</main></div></div>;
}
