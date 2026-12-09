import type { Metadata } from "next";
import { GeistSans } from "geist/font/sans";
import { GeistMono } from "geist/font/mono";
import "./globals.css";
import { Sidebar } from "@/components/Sidebar";
import { getSettings } from "@/lib/settings";

export const metadata: Metadata = {
  title: "Knowledge Studio · Video Editing",
  description: "Persönliche Wissensdatenbank für professionellen Videoschnitt",
};

export const dynamic = "force-dynamic";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const hasKey = !!getSettings().apiKey;
  return (
    <html lang="de" className={`${GeistSans.variable} ${GeistMono.variable}`}>
      <body>
        <div className="shell">
          <Sidebar hasKey={hasKey} />
          <main className="main">{children}</main>
        </div>
      </body>
    </html>
  );
}
