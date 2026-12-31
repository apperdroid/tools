import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "OpenSource Solution Finder", description: "Discover, evaluate and combine open-source GitHub projects." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}