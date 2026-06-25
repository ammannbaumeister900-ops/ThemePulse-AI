import type { Metadata } from "next";

import "@/app/globals.css";

export const metadata: Metadata = {
  title: "AI主线决策看板",
  description: "A股AI产业链主线研究辅助系统"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="zh-CN">
      <body>
        <div className="border-b border-amber-400/30 bg-amber-500/10 px-4 py-2 text-center text-xs text-amber-100">
          本系统仅用于研究辅助，不构成投资建议。
        </div>
        {children}
      </body>
    </html>
  );
}
