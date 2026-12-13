import React from 'react';
import { Download, MessageCircle, FileImage } from 'lucide-react';
import { Language } from '../types/xerox';
import { TRANSLATIONS } from '../i18n/translations';

interface ExportPanelProps {
  language: Language;
  exporting: boolean;
  disabled: boolean;
  estimatedInkSaved?: number;
  outputSizeBytes?: number;
  allowPngExport: boolean;
  onExportPdf: () => void;
  onExportPng: () => void;
  onShareWhatsapp: () => void;
}

export const ExportPanel: React.FC<ExportPanelProps> = ({
  language,
  exporting,
  disabled,
  estimatedInkSaved,
  outputSizeBytes,
  allowPngExport,
  onExportPdf,
  onExportPng,
  onShareWhatsapp,
}) => {
  const t = TRANSLATIONS[language];
  const sizeLabel = outputSizeBytes ? `${Math.max(1, Math.round(outputSizeBytes / 1024))} KB` : 'A4 B&W';

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-4 space-y-3">
      <div className="text-xs font-bold uppercase tracking-wider text-slate-600">
        Quick Action &amp; Export Panel
      </div>
      <div className="grid grid-cols-1 md:grid-cols-12 gap-3">
        <button
          type="button"
          disabled={disabled || exporting}
          onClick={onExportPdf}
          className="md:col-span-6 flex items-center justify-between px-4 py-3 rounded-xl border border-slate-300 bg-slate-50 hover:bg-slate-100 disabled:opacity-50 text-slate-900 font-semibold text-xs sm:text-sm transition-colors"
        >
          <span className="flex items-center gap-2">
            <Download className="w-4 h-4 text-blue-600" />
            {exporting ? 'Generating...' : t.downloadPdf}
          </span>
          <span className="px-2 py-0.5 rounded-md bg-slate-200 text-slate-700 text-[11px]">
            {sizeLabel} • {estimatedInkSaved !== undefined ? `-${estimatedInkSaved}%` : t.inkOptimized}
          </span>
        </button>

        {allowPngExport && (
          <button
            type="button"
            disabled={disabled || exporting}
            onClick={onExportPng}
            className="md:col-span-2 flex items-center justify-center gap-1.5 px-3 py-3 rounded-xl border border-slate-300 bg-white hover:bg-slate-50 disabled:opacity-50 text-slate-700 font-semibold text-xs transition-colors"
          >
            <FileImage className="w-4 h-4 text-indigo-600" />
            {t.downloadPng}
          </button>
        )}

        <button
          type="button"
          disabled={disabled || exporting}
          onClick={onShareWhatsapp}
          className={`${
            allowPngExport ? 'md:col-span-4' : 'md:col-span-6'
          } flex items-center justify-center gap-2 px-4 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-semibold text-xs sm:text-sm shadow-sm transition-colors`}
        >
          <MessageCircle className="w-4 h-4" />
          {t.sendWhatsapp}
        </button>
      </div>
    </div>
  );
};
