import "./globals.css";

export const metadata = {
  title: "Faculty Evaluation System",
  description: "AI-based faculty interview evaluation",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body className="bg-gray-100">{children}</body>
    </html>
  );
}
