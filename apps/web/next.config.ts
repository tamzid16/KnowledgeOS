import type { NextConfig } from "next";
const proxyTarget = process.env.API_PROXY_TARGET ?? "http://localhost:8000";
const nextConfig: NextConfig = {
    reactStrictMode: true,
    output: "standalone",
    async rewrites() {
        return [
            { source: "/backend/:path*", destination: `${proxyTarget}/api/v1/:path*` },
            { source: "/api-docs", destination: `${proxyTarget}/docs` },
            { source: "/api-openapi.json", destination: `${proxyTarget}/openapi.json` },
        ];
    },
};
export default nextConfig;
