"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutGrid, FileUp, Library, BookOpenText, Sparkles, Settings2 } from "lucide-react";

const NAV = [
  { href: "/", label: "Dashboard", icon: LayoutGrid },
  { href: "/import", label: "Transkript-Import", icon: FileUp },
  { href: "/library", label: "Bibliothek", icon: Library },
  { href: "/knowledge", label: "Wissensdatenbank", icon: BookOpenText },
  { href: "/assistant", label: "Wissensassistent", icon: Sparkles },
];

export function Sidebar({ hasKey }: { hasKey: boolean }) {
  const path = usePathname();
  const active = (href: string) => (href === "/" ? path === "/" : path.startsWith(href));
  return (
    <aside className="sidebar">
      <Link href="/" className="brand">
        <div className="brand-mark" />
        <div>
          <div className="brand-name">Knowledge Studio</div>
          <div className="brand-sub">Video Editing</div>
        </div>
      </Link>
      <nav className="nav">
        <div className="nav-label">Studio</div>
        {NAV.map(({ href, label, icon: Icon }) => (
          <Link key={href} href={href} className={active(href) ? "active" : ""}>
            <Icon /> {label}
          </Link>
        ))}
        <div className="nav-label">System</div>
        <Link href="/settings" className={active("/settings") ? "active" : ""}>
          <Settings2 /> Einstellungen
        </Link>
      </nav>
      <div className="sidebar-foot">
        <span className={`dot ${hasKey ? "" : "off"}`} />
        {hasKey ? "Claude verbunden" : "Kein API-Schlüssel"}
      </div>
    </aside>
  );
}
