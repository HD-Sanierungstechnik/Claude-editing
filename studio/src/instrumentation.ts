// Beim Serverstart liegengebliebene Analysen fortsetzen
export async function register() {
  if (process.env.NEXT_RUNTIME === "nodejs") {
    const { kickWorker } = await import("./lib/worker");
    kickWorker();
  }
}
