import type { Metadata } from "next";
import { Toaster } from "sonner";
import { AuthProvider } from "@/components/auth-provider";
import { ThemeProvider } from "@/components/theme-provider";
import "./globals.css";
export const metadata: Metadata = { title: "KnowledgeOS — AI Knowledge Workspace", description: "A retrieval-grounded workspace for your documents." };
export default function RootLayout({ children }: Readonly<{
    children: React.ReactNode;
}>) {
    return <html lang="en" suppressHydrationWarning><body><ThemeProvider><AuthProvider>{children}</AuthProvider><Toaster richColors position="top-right"/></ThemeProvider></body></html>;
}
