import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Native/serverseitige Pakete nicht bundeln
  serverExternalPackages: ["better-sqlite3", "unpdf", "mammoth"],
  experimental: {
    serverActions: { bodySizeLimit: "60mb" },
  },
};

export default nextConfig;
