import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";
import { Navbar } from "@/components/Navbar";
import { FloatingLogos } from "@/components/FloatingLogos";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains",
  display: "swap",
});

export const metadata: Metadata = {
  title: "PlaceMentor — AI Placement & Skill-Gap Mentor",
  description:
    "PlaceMentor helps students identify skill gaps, build a focused 7-day plan, and prepare for placements with AI-driven guidance.",
  icons: {
    icon: "/favicon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} ${jetbrainsMono.variable}`}>
      <body className="min-h-screen bg-bg-base text-text-primary antialiased">
        <FloatingLogos />
        <div className="relative z-10 min-h-screen">
          <Navbar />
          <div className="relative">{children}</div>
        </div>
      </body>
    </html>
  );
}
