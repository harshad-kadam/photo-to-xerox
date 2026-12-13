import React, { useRef } from 'react';
import {
  Camera,
  FileUp,
  FolderOpen,
  ScanLine,
  Sun,
  Maximize2,
  Sparkles,
  Contrast,
  LayoutGrid,
  FileSpreadsheet,
} from 'lucide-react';
import { InkMode, Language, PageLayout, ProcessingOptions } from '../types/xerox';
import { TRANSLATIONS } from '../i18n/translations';

interface SidebarProps {
  language: Language;
  options: ProcessingOptions;
  onChange: (next: ProcessingOptions) => void;
  onFileSelected: (file: File) => void;
  onBatchFilesSelected: (files: File[]) => void;
  batchCount: number;
}

export const Sidebar: React.FC<SidebarProps> = ({
  language,
  options,
  onChange,
  onFileSelected,
  onBatchFilesSelected,
  batchCount,
}) => {
  const t = TRANSLATIONS[language];
  const fileInputRef = useRef<HTMLInputElement>(null);
  const cameraInputRef = useRef<HTMLInputElement>(null);
  const batchInputRef = useRef<HTMLInputElement>(null);

  const toggle = (key: keyof ProcessingOptions) => {
    onChange({ ...options, [key]: !options[key] });
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const dropped = Array.from(e.dataTransfer.files);
    if (dropped.length === 1) {
      onFileSelected(dropped[0]);
    } else if (dropped.length > 1) {
      onBatchFilesSelected(dropped);
    }
  };

  const inkModes: { id: InkMode; label: string }[] = [
    { id: 'ink_saver', label: t.inkSaver },
    { id: 'standard', label: t.standardXerox },
    { id: 'high_contrast', label: t.highContrast },
    { id: 'grayscale_photo', label: t.grayscalePhoto },
  ];

  const layouts: { id: PageLayout; label: string }[] = [
    { id: 'a4_single', label: t.a4Single },
    { id: 'id_card_2in1', label: t.idCard2in1 },
    { id: 'two_up', label: t.multiUp2 },
    { id: 'four_up', label: t.multiUp4 },
  ];

  return (
    <aside className="w-full lg:w-80 shrink-0 bg-white rounded-xl border border-slate-200 shadow-sm p-4 space-y-5">
      <h2 className="text-sm font-bold text-slate-800 tracking-tight">{t.sidebarTitle}</h2>

      {/* Upload Dropzone */}
      <div
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
        className="border-2 border-dashed border-slate-300 rounded-xl p-3.5 bg-slate-50 hover:border-blue-400 transition-colors"
      >
        <p className="text-xs font-medium text-slate-600 text-center mb-3">{t.dropHint}</p>
        <div className="grid grid-cols-3 gap-2">
          <button
            type="button"
            onClick={() => cameraInputRef.current?.click()}
            className="flex flex-col items-center justify-center gap-1 p-2 rounded-lg bg-white border border-slate-200 hover:border-blue-400 text-xs text-slate-700"
          >
            <Camera className="w-4 h-4 text-blue-600" />
            <span>Camera</span>
          </button>
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="flex flex-col items-center justify-center gap-1 p-2 rounded-lg bg-white border border-slate-200 hover:border-blue-400 text-xs text-slate-700"
          >
            <FileUp className="w-4 h-4 text-rose-600" />
            <span>PDF</span>
          </button>
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="flex flex-col items-center justify-center gap-1 p-2 rounded-lg bg-white border border-slate-200 hover:border-blue-400 text-xs text-slate-700"
          >
            <FolderOpen className="w-4 h-4 text-amber-600" />
            <span>Files</span>
          </button>
        </div>
        <input
          ref={fileInputRef}
          type="file"
          accept="image/jpeg,image/png,image/webp,application/pdf"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) onFileSelected(f);
          }}
        />
        <input
          ref={cameraInputRef}
          type="file"
          accept="image/*"
          capture="environment"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) onFileSelected(f);
          }}
        />
      </div>

      {/* AI Image Clean-Up Modes */}
      <div className="space-y-2">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          {t.cleanupModes}
        </h3>
        <div className="space-y-1.5">
          {[
            { key: 'auto_document_detect' as const, label: t.autoDetect, icon: <ScanLine className="w-3.5 h-3.5" /> },
            { key: 'pure_white_background' as const, label: t.pureWhite, icon: <Sun className="w-3.5 h-3.5" /> },
            { key: 'perspective_deskew' as const, label: t.deskew, icon: <Maximize2 className="w-3.5 h-3.5" /> },
            { key: 'anti_blur_sharpen' as const, label: t.sharpen, icon: <Sparkles className="w-3.5 h-3.5" /> },
            { key: 'shadow_crease_remover' as const, label: t.shadowRemover, icon: <Contrast className="w-3.5 h-3.5" /> },
          ].map((item) => {
            const active = Boolean(options[item.key]);
            return (
              <button
                key={item.key}
                type="button"
                onClick={() => toggle(item.key)}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-xs font-medium border transition-colors ${
                  active
                    ? 'bg-indigo-50 border-indigo-300 text-indigo-900'
                    : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-50'
                }`}
              >
                <span className="flex items-center gap-2">
                  {item.icon}
                  {item.label}
                </span>
                <span
                  className={`w-2 h-2 rounded-full ${active ? 'bg-indigo-600' : 'bg-slate-300'}`}
                />
              </button>
            );
          })}
        </div>
      </div>

      {/* Xerox Ink & Toner Optimization */}
      <div className="space-y-2">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          {t.inkOptimization}
        </h3>
        <div className="space-y-1.5">
          {inkModes.map((m) => (
            <label
              key={m.id}
              className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs border cursor-pointer transition-colors ${
                options.ink_mode === m.id
                  ? 'bg-blue-50 border-blue-300 text-blue-900 font-semibold'
                  : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50'
              }`}
            >
              <input
                type="radio"
                name="ink_mode"
                checked={options.ink_mode === m.id}
                onChange={() => onChange({ ...options, ink_mode: m.id })}
                className="accent-blue-600"
              />
              <span>{m.label}</span>
            </label>
          ))}
        </div>

        <div className="pt-2 space-y-2">
          <div>
            <div className="flex justify-between text-[11px] text-slate-600 mb-1">
              <span>Contrast Boost</span>
              <span>{options.contrast_boost.toFixed(2)}x</span>
            </div>
            <input
              type="range"
              min="0.6"
              max="1.8"
              step="0.05"
              value={options.contrast_boost}
              onChange={(e) => onChange({ ...options, contrast_boost: parseFloat(e.target.value) })}
              className="w-full accent-blue-600"
            />
          </div>
          <div>
            <div className="flex justify-between text-[11px] text-slate-600 mb-1">
              <span>Brightness</span>
              <span>{options.brightness_offset > 0 ? `+${options.brightness_offset}` : options.brightness_offset}</span>
            </div>
            <input
              type="range"
              min="-40"
              max="40"
              step="2"
              value={options.brightness_offset}
              onChange={(e) => onChange({ ...options, brightness_offset: parseInt(e.target.value, 10) })}
              className="w-full accent-blue-600"
            />
          </div>
        </div>
      </div>

      {/* Print Layout & Templates */}
      <div className="space-y-2">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          {t.printLayout}
        </h3>
        <div className="space-y-1.5">
          {layouts.map((l) => (
            <button
              key={l.id}
              type="button"
              onClick={() => onChange({ ...options, page_layout: l.id })}
              className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-xs border text-left transition-colors ${
                options.page_layout === l.id
                  ? 'bg-indigo-50 border-indigo-300 text-indigo-900 font-semibold'
                  : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50'
              }`}
            >
              <LayoutGrid className="w-3.5 h-3.5 shrink-0" />
              <span>{l.label}</span>
            </button>
          ))}

          <label className="flex items-center justify-between px-3 py-2 rounded-lg text-xs border border-slate-200 cursor-pointer hover:bg-slate-50">
            <span className="flex items-center gap-2 text-slate-700">
              <FileSpreadsheet className="w-3.5 h-3.5" />
              {t.holePunch}
            </span>
            <input
              type="checkbox"
              checked={options.hole_punch_margin}
              onChange={() => toggle('hole_punch_margin')}
              className="accent-indigo-600"
            />
          </label>
        </div>
      </div>

      {/* Batch Action */}
      <div className="pt-1 border-t border-slate-200">
        <button
          type="button"
          onClick={() => batchInputRef.current?.click()}
          className="w-full py-2 px-3 rounded-lg border border-slate-300 bg-slate-50 hover:bg-slate-100 text-xs font-medium text-slate-700 transition-colors"
        >
          + Add Multiple Pages ({batchCount} queued)
        </button>
        <input
          ref={batchInputRef}
          type="file"
          multiple
          accept="image/jpeg,image/png,image/webp,application/pdf"
          className="hidden"
          onChange={(e) => {
            const list = e.target.files ? Array.from(e.target.files) : [];
            if (list.length > 0) onBatchFilesSelected(list);
          }}
        />
      </div>
    </aside>
  );
};
