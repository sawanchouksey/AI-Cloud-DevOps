import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
    title: "AI Digital Twin",
    description: "Conversational AI Digital Twin powered by AWS Bedrock",
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en">
            <body className="antialiased">{children}</body>
        </html>
    );
}
