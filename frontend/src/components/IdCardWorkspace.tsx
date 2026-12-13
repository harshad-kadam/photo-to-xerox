import React, { useRef } from 'react';
import { CreditCard, Upload } from 'lucide-react';

interface IdCardWorkspaceProps {
  frontFile: File | null;
  backFile: File | null;
  onFrontChange: (file: File) => void;
  onBackChange: (file: File) => void;
}

export const IdCardWorkspace: React.FC<IdCardWorkspaceProps> = ({
  frontFile,
  backFile,
  onFrontChange,
  onBackChange,
}) => {
  const frontRef = useRef<HTMLInputElement>(null);
  const backRef = useRef<HTMLInputElement>(null);

  const renderSlot = (
    title: string,
    file: File | null,
    inputRef: React.RefObject<HTMLInputElement>,
    onFile: (f: File) => void,
  ) => (
    <div className="border-2 border-dashed border-slate-300 rounded-xl p-6 bg-slate-50 flex flex-col items-center justify-center text-center">
      <CreditCard className="w-8 h-8 text-indigo-600 mb-2" />
      <h4 className="text-sm font-semibold text-slate-800">{title}</h4>
      <p className="text-xs text-slate-500 mt-1 mb-3">
        {file ? `${file.name} (${Math.round(file.size / 1024)} KB)` : 'Upload JPEG, PNG, or WebP'}
      </p>
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white border border-slate-300 hover:border-indigo-400 text-xs font-medium text-slate-700"
      >
        <Upload className="w-3.5 h-3.5" />
        {file ? 'Replace Photo' : 'Select Photo'}
      </button>
      <input
        ref={inputRef}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        className="hidden"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) onFile(f);
        }}
      />
    </div>
  );

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-800">ID Card 2-in-1 (Front &amp; Back on 1 A4 Page)</h3>
        <p className="text-xs text-slate-500 mt-0.5">
          Automatically cleans shadows, straightens both sides, and places them neatly on a single A4 Xerox sheet.
        </p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {renderSlot('Front Side of ID Card', frontFile, frontRef, onFrontChange)}
        {renderSlot('Back Side of ID Card', backFile, backRef, onBackChange)}
      </div>
    </div>
  );
};
