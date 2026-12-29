import type { Metadata } from "next";
import { Fraunces, Noto_Sans_Myanmar, Source_Sans_3 } from "next/font/google";
import { AuthProvider } from "@/hooks/useAuth";
import "./globals.css";

const sans = Source_Sans_3({
  subsets: ["latin"],
  variable: "--font-sans",
});

const display = Fraunces({
  subsets: ["latin"],
  variable: "--font-display",
});

const myanmar = Noto_Sans_Myanmar({
  subsets: ["myanmar"],
  weight: ["400", "600", "700"],
  variable: "--font-myanmar",
});

export const metadata: Metadata = {
  title: "NOTICE2ACTION",
  description: "Turn complicated documents into clear actions.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={`${sans.variable} ${display.variable} ${myanmar.variable} antialiased`}>
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
