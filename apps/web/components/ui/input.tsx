import * as React from "react";
import { cn } from "@/lib/utils";
export function Input({ className, ...props }: React.InputHTMLAttributes<HTMLInputElement>) { return <input className={cn("h-10 w-full rounded-lg border bg-[var(--card)] px-3 text-sm placeholder:text-[var(--muted-foreground)] focus:ring-2 focus:ring-zinc-400", className)} {...props}/>; }
