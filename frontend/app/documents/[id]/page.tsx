import DocumentDetailClient from "./DocumentDetailClient";

export function generateStaticParams() {
  return [{ id: "demo" }];
}

export default function DocumentDetailPage() {
  return <DocumentDetailClient />;
}
