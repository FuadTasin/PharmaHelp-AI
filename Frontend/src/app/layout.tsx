import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PharmHelp AI",
  description: "AI-Powered Pharmacy Business Intelligence Platform",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen">{children}</body>
    </html>
  );
}