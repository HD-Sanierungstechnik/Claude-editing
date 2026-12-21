import { notFound } from "next/navigation";
import { getTranscript } from "@/lib/queries";
import { getSettings } from "@/lib/settings";
import { TranscriptDetail } from "./TranscriptDetail";

export const dynamic = "force-dynamic";

export default async function TranscriptPage({ params }: { params: Promise<{ id: string }> }) {
  const t = getTranscript(Number((await params).id));
  if (!t) notFound();
  const { raw_content: _raw, segments: _seg, ...rest } = t;
  return (
    <div className="page" style={{ maxWidth: 1400 }}>
      <TranscriptDetail t={rest} hasKey={!!getSettings().apiKey || !!process.env.STUDIO_FAKE_AI} />
    </div>
  );
}
