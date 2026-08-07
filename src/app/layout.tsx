import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Deliber8 — AI Agent City Planning Committee",
  description:
    "Multi-agent civic deliberation with cited, trade-off-transparent recommendations for Hialeah, FL.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full overflow-hidden">{children}</body>
    </html>
  );
}
