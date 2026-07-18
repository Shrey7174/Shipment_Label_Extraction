import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Prozo Agentic AI",
  description: "Shipment Label Extraction System",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased text-gray-900 bg-gray-50">
        {children}
      </body>
    </html>
  );
}