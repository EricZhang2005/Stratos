/** @type {import('next').NextConfig} */
const nextConfig = {
    async rewrites() {
      return [
        {
          source: "/backend/:path*",
          destination: `${process.env.NEXT_PUBLIC_API_BASE_URL}/:path*`,
        },
      ];
    },
    images: {
      remotePatterns: [{ protocol: "https", hostname: "**" }],
    },
  };
  
  module.exports = nextConfig;