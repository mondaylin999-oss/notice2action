export function resolveDocumentId(paramId: string | string[] | undefined): string {
  const fallback = Array.isArray(paramId) ? paramId[0] || "" : paramId || "";
  if (typeof window === "undefined") return fallback;
  const segments = window.location.pathname.split("/").filter(Boolean);
  const index = segments.lastIndexOf("documents");
  const fromPath = index >= 0 && segments[index + 1] ? decodeURIComponent(segments[index + 1]) : "";
  if (fromPath && fromPath !== "upload") return fromPath;
  return fallback;
}
