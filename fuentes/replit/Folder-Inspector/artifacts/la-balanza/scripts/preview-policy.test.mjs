import test from "node:test";
import assert from "node:assert/strict";
import { mediaKind, validateMediaInfo, PDF_SIZE_LIMIT } from "../lib/previewPolicy.ts";
import { safePath } from "../lib/managerCore.ts";

test("recognizes containers without promising proprietary drawings or codecs", () => {
  for (const ext of ["mp4", "MOV", "webm", "mkv", "3gp", "avi", "mpeg"]) {
    assert.equal(mediaKind(`local.${ext}`), "video");
  }
  assert.equal(mediaKind("libro.PDF"), "pdf");
  for (const name of ["a.clip", "a.psd", "a.kra", "a.pdf.exe", "a.mp3"]) assert.equal(mediaKind(name), null);
});

test("PDF sizes are bounded; video streams may be larger than RAM", () => {
  for (const size of [1, PDF_SIZE_LIMIT]) assert.doesNotThrow(() => validateMediaInfo("pdf", { exists: true, size }));
  assert.throws(() => validateMediaInfo("pdf", { exists: true, size: PDF_SIZE_LIMIT + 1 }), /256 MB/);
  assert.doesNotThrow(() => validateMediaInfo("video", { exists: true, size: 8 * 1024 ** 3 }));
});

test("missing, empty and unknown-sized files fail explicitly", () => {
  for (const kind of ["pdf", "video"]) {
    for (const info of [{ exists: false }, { exists: true, size: 0 }, { exists: true },
      { exists: true, size: NaN }, { exists: true, size: -1 }, { exists: true, isDirectory: true, size: 10 }]) {
      assert.throws(() => validateMediaInfo(kind, info));
    }
  }
});

test("preview rejects remote URLs and private paths before opening a decoder", () => {
  for (const uri of ["https://example.com/a.pdf", "content://something/a.mp4", "file:///data/private/a.pdf"]) {
    assert.throws(() => safePath(uri, true));
  }
  assert.doesNotThrow(() => safePath("file:///storage/emulated/0/Download/libro.pdf", true));
});
