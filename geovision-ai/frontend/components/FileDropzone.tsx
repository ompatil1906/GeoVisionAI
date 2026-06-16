"use client";

import { UploadCloud } from "lucide-react";

type FileDropzoneProps = {
  label: string;
  file: File | null;
  onChange: (file: File | null) => void;
};

export function FileDropzone({ label, file, onChange }: FileDropzoneProps) {
  return (
    <label className="block rounded-lg border border-dashed border-slate-300 bg-white p-4 transition hover:border-cyan-500 hover:bg-cyan-50/40">
      <div className="flex items-center gap-3">
        <div className="grid h-10 w-10 shrink-0 place-items-center rounded-lg bg-slate-100 text-slate-700">
          <UploadCloud size={20} aria-hidden="true" />
        </div>
        <div className="min-w-0">
          <span className="block text-sm font-medium text-slate-900">{label}</span>
          <span className="block truncate text-xs text-slate-500">
            {file ? file.name : "JPG, PNG, TIF, or TIFF"}
          </span>
        </div>
      </div>
      <input
        className="sr-only"
        type="file"
        accept=".jpg,.jpeg,.png,.tif,.tiff"
        onChange={(event) => onChange(event.target.files?.[0] ?? null)}
      />
    </label>
  );
}

