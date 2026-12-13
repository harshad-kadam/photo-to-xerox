import React, { useRef } from 'react';
import { ArrowDown, ArrowUp, Layers, Plus, Trash2 } from 'lucide-react';

interface BinderWorkspaceProps {
  files: File[];
  onChange: (files: File[]) => void;
}

export const BinderWorkspace: React.FC<BinderWorkspaceProps> = ({ files, onChange }) => {
  const inputRef = useRef<HTMLInputElement>(null);

  const move = (index: number, delta: -1 | 1) => {
    const target = index + delta;
    if (target < 0 || target >= files.length) return;
    const copy = [...files];
    const [item] = copy.splice(index, 1);
    copy.splice(target, 0, item);
    onChange(copy);
  };

  const remove = (index: number) => {
    onChange(files.filter((_, i) => i !== index));
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-sm font-bold text-slate-800">Multi-Photo to PDF Binder</h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Combine multiple WhatsApp photos or PDFs into one crisp B&amp;W A4 Xerox PDF.
          </p>
        </div>
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold"
        >
          <Plus className="w-3.5 h-3.5" />
          Add Pages
        </button>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept="image/jpeg,image/png,image/webp,application/pdf"
          className="hidden"
          onChange={(e) => {
            const added = e.target.files ? Array.from(e.target.files) : [];
            if (added.length > 0) onChange([...files, ...added]);
          }}
        />
      </div>

      {files.length === 0 ? (
        <div className="border-2 border-dashed border-slate-300 rounded-xl p-10 text-center text-slate-500 text-xs">
          <Layers className="w-8 h-8 text-slate-400 mx-auto mb-2" />
          No pages queued yet. Click &ldquo;Add Pages&rdquo; to build your A4 Xerox binder.
        </div>
      ) : (
        <ul className="divide-y divide-slate-200 border border-slate-200 rounded-xl overflow-hidden">
          {files.map((file, idx) => (
            <li
              key={`${file.name}-${idx}`}
              className="flex items-center justify-between px-4 py-2.5 bg-white hover:bg-slate-50 text-xs"
            >
              <div className="flex items-center gap-3 min-w-0">
                <span className="w-6 h-6 rounded-full bg-slate-100 text-slate-700 font-semibold flex items-center justify-center shrink-0">
                  {idx + 1}
                </span>
                <span className="truncate font-medium text-slate-800">{file.name}</span>
                <span className="text-slate-400 shrink-0">{Math.round(file.size / 1024)} KB</span>
              </div>
              <div className="flex items-center gap-1 shrink-0">
                <button
                  type="button"
                  onClick={() => move(idx, -1)}
                  disabled={idx === 0}
                  className="p-1 rounded hover:bg-slate-200 disabled:opacity-30"
                  title="Move Up"
                >
                  <ArrowUp className="w-3.5 h-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => move(idx, 1)}
                  disabled={idx === files.length - 1}
                  className="p-1 rounded hover:bg-slate-200 disabled:opacity-30"
                  title="Move Down"
                >
                  <ArrowDown className="w-3.5 h-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => remove(idx)}
                  className="p-1 rounded hover:bg-rose-100 text-rose-600"
                  title="Remove"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};
