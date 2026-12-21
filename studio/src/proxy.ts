import { NextResponse, type NextRequest } from "next/server";

// Optionaler Passwortschutz (Basic Auth), sobald STUDIO_PASSWORD gesetzt ist –
// Pflicht, wenn die App öffentlich im Internet erreichbar ist.
export function proxy(req: NextRequest) {
  const pw = process.env.STUDIO_PASSWORD;
  if (!pw) return NextResponse.next();
  const header = req.headers.get("authorization") ?? "";
  const [scheme, encoded] = header.split(" ");
  if (scheme === "Basic" && encoded) {
    const decoded = atob(encoded);
    const given = decoded.slice(decoded.indexOf(":") + 1);
    if (given === pw) return NextResponse.next();
  }
  return new NextResponse("Anmeldung erforderlich", {
    status: 401,
    headers: { "WWW-Authenticate": 'Basic realm="Knowledge Studio", charset="UTF-8"' },
  });
}

export const config = { matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"] };
