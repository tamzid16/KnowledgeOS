"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { Layers3 } from "lucide-react";
import { toast } from "sonner";
import { useAuth } from "@/components/auth-provider";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";
export default function LoginPage() {
    const router = useRouter();
    const { refresh } = useAuth();
    const [loading, setLoading] = useState(false);
    async function submit(e: FormEvent<HTMLFormElement>) { e.preventDefault(); const data = new FormData(e.currentTarget); setLoading(true); try {
        await api.login({ email: String(data.get("email")), password: String(data.get("password")) });
        await refresh();
        router.replace("/dashboard");
    }
    catch (err) {
        toast.error(err instanceof Error ? err.message : "Login failed");
    }
    finally {
        setLoading(false);
    } }
    return <main className="grid min-h-screen place-items-center px-4"><div className="w-full max-w-md"><Link href="/" className="mb-6 flex items-center justify-center gap-2 font-semibold"><Layers3 className="h-5 w-5"/>KnowledgeOS</Link><Card><CardHeader><CardTitle className="text-xl">Welcome back</CardTitle><CardDescription>Sign in to your knowledge workspace.</CardDescription></CardHeader><CardContent><form className="space-y-4" onSubmit={submit}><label className="block text-sm font-medium">Email<Input name="email" type="email" required className="mt-1.5" autoComplete="email"/></label><label className="block text-sm font-medium">Password<Input name="password" type="password" required className="mt-1.5" autoComplete="current-password"/></label><Button className="w-full" disabled={loading}>{loading ? "Signing in…" : "Sign in"}</Button></form><p className="mt-5 text-center text-sm text-[var(--muted-foreground)]">No account? <Link className="font-medium text-[var(--foreground)] underline-offset-4 hover:underline" href="/signup">Create one</Link></p></CardContent></Card></div></main>;
}
