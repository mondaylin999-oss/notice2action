"use client";

import { useRef, useState } from "react";
import { Upload } from "lucide-react";

const ACCEPT = ".pdf,.docx,.png,.jpg,.jpeg";

export function UploadDropzone({
  onFiles,
  disabled,
}: {
  onFiles: (files: File[]) => void;
  disabled?: boolean;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  const handleFiles = (list: FileList | null) => {
    if (!list) return;
    onFiles(Array.from(list));
  };

  return (
    <div
      className={`card cursor-pointer border-dashed p-8 text-center md:p-12 ${
        dragging ? "border-[var(--accent)] bg-[var(--accent-soft)]" : ""
      }`}
      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        handleFiles(event.dataTransfer.files);
      }}
      onClick={() => inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPT}
        multiple
        className="hidden"
        disabled={disabled}
        onChange={(event) => handleFiles(event.target.files)}
      />
      <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-[var(--teal-soft)] text-[var(--accent-2)]">
        <Upload size={22} />
      </div>
      <h3 className="mt-4 text-xl font-semibold">Drop documents here</h3>
      <p className="mt-2 text-sm text-[var(--muted)]">PDF, DOCX, PNG, or JPG. Multiple files are supported.</p>
      <button type="button" className="btn btn-secondary mt-5">
        Browse files
      </button>
    </div>
  );
}
