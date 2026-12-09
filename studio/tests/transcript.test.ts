import { test } from "node:test";
import assert from "node:assert/strict";
import { normalizeTranscript, locateQuote, contentHash, secondsAt, youtubeId, chunkText } from "../src/lib/transcript.ts";

const yt = `0:00
Hey Leute, heute zeige ich euch Speed Ramping.
0:04
Zuerst setzt ihr zwei Keyframes
auf die Geschwindigkeit.
1:02:15
Dann zieht ihr die Kurve flach, damit es weich wirkt.`;

test("YouTube-Transkript mit Zeitmarken", () => {
  const r = normalizeTranscript(yt);
  assert.equal(r.hasTimestamps, true);
  assert.ok(!r.text.includes("0:04"));
  assert.equal(r.segments.length, 3);
  const pos = r.text.indexOf("Dann zieht");
  assert.equal(secondsAt(r.segments, pos), 3735);
  assert.equal(secondsAt(r.segments, r.text.indexOf("Keyframes")), 4);
});

test("Inline-Zeitmarken und SRT", () => {
  const a = normalizeTranscript("00:01 Eins zwei drei.\n00:05 Vier fünf.\n00:09 Sechs.\n00:12 Sieben.");
  assert.equal(a.hasTimestamps, true);
  assert.equal(a.text, "Eins zwei drei. Vier fünf. Sechs. Sieben.");
  const srt = normalizeTranscript("1\n00:00:01,000 --> 00:00:03,000\nHallo Welt\n\n2\n00:00:04,000 --> 00:00:06,000\nZweite Zeile\n\n3\n00:00:07,000 --> 00:00:09,000\nDritte");
  assert.equal(srt.text, "Hallo Welt Zweite Zeile Dritte");
  assert.equal(secondsAt(srt.segments, srt.text.indexOf("Dritte")), 7);
});

test("Freitext bleibt in Absätzen", () => {
  const r = normalizeTranscript("Erster Absatz\nzweite Zeile.\n\nZweiter Absatz.");
  assert.equal(r.hasTimestamps, false);
  assert.equal(r.text, "Erster Absatz zweite Zeile.\n\nZweiter Absatz.");
});

test("Zitat wird trotz abweichender Satzzeichen gefunden", () => {
  const text = "Also: Zuerst setzt ihr zwei Keyframes auf die Geschwindigkeit, dann zieht ihr die Kurve flach.";
  const m = locateQuote(text, "zuerst setzt ihr zwei Keyframes auf die Geschwindigkeit dann");
  assert.ok(m && m.exact);
  assert.equal(text.slice(m!.start, m!.end), "Zuerst setzt ihr zwei Keyframes auf die Geschwindigkeit, dann");
  assert.equal(locateQuote(text, "Das steht hier überhaupt nicht drin"), null);
});

test("Hash ignoriert Formatierung", () => {
  assert.equal(contentHash("Hallo,  Welt!"), contentHash("hallo welt"));
});

test("YouTube-ID und Chunking", () => {
  assert.equal(youtubeId("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10"), "dQw4w9WgXcQ");
  assert.equal(youtubeId("https://youtu.be/dQw4w9WgXcQ"), "dQw4w9WgXcQ");
  const chunks = chunkText("a. ".repeat(1000), 500);
  assert.equal(chunks.map((c) => c.text).join(""), "a. ".repeat(1000));
});
