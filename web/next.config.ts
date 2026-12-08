import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Driver Oracle (oracledb) roda no Node do servidor e não deve ser empacotado pelo bundler.
  serverExternalPackages: ["oracledb"],
};

export default nextConfig;
