import "./globals.css";
import GoogleProvider from "@/components/auth/GoogleProvider";

export const metadata = {
  title: "Flare",
  description: "A School Emergency Communication System",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <GoogleProvider>{children}</GoogleProvider>
      </body>
    </html>
  );
}