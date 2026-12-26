"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Menu, X, Hexagon } from "lucide-react";

const navItems = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/plan", label: "My Plan" },
  { href: "/interview", label: "Mock Interview" },
  { href: "/chat", label: "AI Mentor" },
];

export function Navbar() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  const isActive = (href: string) => {
    if (href === "/dashboard") return pathname === "/dashboard";
    return pathname?.startsWith(href);
  };

  return (
    <header className="sticky top-0 z-50 border-b border-border-subtle bg-[rgba(7,24,45,0.82)] backdrop-blur-md">
      <div className="section-container">
        <div className="flex h-16 items-center justify-between gap-4">
          <Link href="/" className="flex items-center gap-2.5 text-text-primary" aria-label="PlaceMentor home">
            <span className="inline-flex h-8 w-8 items-center justify-center rounded-[10px] border border-border-strong bg-bg-elevated text-accent-secondary">
              <Hexagon size={18} strokeWidth={1.8} />
            </span>
            <span className="text-[15px] font-semibold tracking-tight">
              Place<span className="text-accent-light">Mentor</span>
            </span>
          </Link>

          <nav className="hidden items-center gap-1 md:flex" aria-label="Primary navigation">
            {navItems.map((item) => {
              const active = isActive(item.href);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`relative rounded-md px-3 py-2 text-sm font-medium transition-colors duration-200 ${
                    active
                      ? "text-text-primary"
                      : "text-text-secondary hover:text-text-primary hover:bg-[rgba(255,255,255,0.03)]"
                  }`}
                >
                  {item.label}
                  {active && (
                    <span className="absolute inset-x-3 -bottom-[13px] h-[2px] rounded-full bg-accent-primary" />
                  )}
                </Link>
              );
            })}
          </nav>

          <div className="hidden items-center gap-3 md:flex">
            <Link
              href="/onboarding"
              className="text-sm font-medium text-text-secondary hover:text-text-primary transition-colors"
            >
              Sign in
            </Link>
            <Link href="/onboarding" className="btn-primary !py-2 !px-4">
              Get started
            </Link>
          </div>

          <button
            type="button"
            className="inline-flex h-10 w-10 items-center justify-center rounded-md border border-border-subtle text-text-secondary hover:text-text-primary hover:bg-[rgba(255,255,255,0.04)] md:hidden"
            aria-label={open ? "Close menu" : "Open menu"}
            aria-expanded={open}
            onClick={() => setOpen((v) => !v)}
          >
            {open ? <X size={18} /> : <Menu size={18} />}
          </button>
        </div>
      </div>

      {open && (
        <div className="border-t border-border-subtle bg-[rgba(10,28,49,0.98)] md:hidden">
          <nav className="section-container py-3 flex flex-col" aria-label="Mobile navigation">
            {navItems.map((item) => {
              const active = isActive(item.href);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={() => setOpen(false)}
                  className={`rounded-md px-3 py-2.5 text-sm font-medium ${
                    active
                      ? "text-text-primary bg-[rgba(71,125,187,0.12)]"
                      : "text-text-secondary hover:text-text-primary hover:bg-[rgba(255,255,255,0.03)]"
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
            <div className="mt-3 flex gap-2 px-1">
              <Link href="/onboarding" onClick={() => setOpen(false)} className="btn-secondary flex-1">
                Sign in
              </Link>
              <Link href="/onboarding" onClick={() => setOpen(false)} className="btn-primary flex-1">
                Get started
              </Link>
            </div>
          </nav>
        </div>
      )}
    </header>
  );
}

export default Navbar;
