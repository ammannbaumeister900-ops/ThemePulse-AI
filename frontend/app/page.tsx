import { MainlineDashboard } from "@/app/MainlineDashboard";
import { getMainlineDecisions } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const data = await getMainlineDecisions();

  return <MainlineDashboard data={data} />;
}
