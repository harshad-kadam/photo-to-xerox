import React, { useState } from 'react';
import { RotateCw, ZoomIn, ZoomOut, RotateCcw, CheckCircle2, AlertTriangle, Upload } from 'lucide-react';
import { Language, PreviewResponse, ProcessingOptions } from '../types/xerox';
import { TRANSLATIONS } from '../i18n/translations';

interface PreviewWorkspaceProps {
  language: Language;
  preview: PreviewResponse | null;
  loading: boolean;
  error: string | null;
  options: ProcessingOptions;
  onOptionsChange: (next: ProcessingOptions) => void;
  onReset: () => void;
  onSelectFileClick: () => void;
}

export const PreviewWorkspace: React.FC<PreviewWorkspaceProps> = ({
  language,
  preview,
  loading,
  error,
  options,
  onOptionsChange,
  onReset,
  onSelectFileClick,
}) => {
  const t = TRANSLATIONS[language];
  const [zoom, setZoom] = useState(1);
  const [splitMode, setSplitMode] = useState<'side_by_side' | 'slider'>('side_by_side');
  const [sliderPos, setSliderPos] = useState(50);

  const rotate90 = () => {
    onOptionsChange({
      ...options,
      rotation_degrees: (options.rotation_degrees + 90) % 360,
    });
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
      {/* Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 border-b border-slate-200 bg-slate-50">
        <span className="text-xs font-bold tracking-wider text-slate-700 uppercase">
          {t.previewTitle}
        </span>
        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex rounded-lg border border-slate-200 bg-white p-0.5 text-xs">
            <button
              type="button"
              onClick={() => setSplitMode('side_by_side')}
              className={`px-2.5 py-1 rounded-md ${
                splitMode === 'side_by_side' ? 'bg-slate-800 text-white' : 'text-slate-600'
              }`}
            >
              Side-by-Side
            </button>
            <button
              type="button"
              onClick={() => setSplitMode('slider')}
              className={`px-2.5 py-1 rounded-md ${
                splitMode === 'slider' ? 'bg-slate-800 text-white' : 'text-slate-600'
              }`}
            >
              Compare Slider
            </button>
          </div>
          <button
            type="button"
            onClick={() => setZoom((z) => Math.max(0.6, +(z - 0.2).toFixed(1)))}
            className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white hover:bg-slate-100 text-xs text-slate-700"
            title="Zoom Out"
          >
            <ZoomOut className="w-3.5 h-3.5" />
          </button>
          <button
            type="button"
            onClick={() => setZoom((z) => Math.min(2.0, +(z + 0.2).toFixed(1)))}
            className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white hover:bg-slate-100 text-xs text-slate-700"
            title="Zoom In"
          >
            <ZoomIn className="w-3.5 h-3.5" />
          </button>
          <button
            type="button"
            onClick={rotate90}
            className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white hover:bg-slate-100 text-xs text-slate-700"
          >
            <RotateCw className="w-3.5 h-3.5" />
            Rotate
          </button>
          <button
            type="button"
            onClick={() => {
              setZoom(1);
              onReset();
            }}
            className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white hover:bg-slate-100 text-xs text-slate-700"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            Reset
          </button>
        </div>
      </div>

      {/* Error banner */}
      {error && (
        <div className="m-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Preview Canvas */}
      {!preview && !loading ? (
        <div className="p-12 text-center checker-bg">
          <div className="max-w-md mx-auto bg-white/95 rounded-2xl p-8 border border-slate-200 shadow-sm">
            <Upload className="w-10 h-10 text-blue-600 mx-auto mb-3" />
            <h3 className="text-base font-semibold text-slate-800 mb-1">
              Upload a Mobile Photo or PDF
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Your file is processed strictly in-memory and never stored on any server.
            </p>
            <button
              type="button"
              onClick={onSelectFileClick}
              className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold shadow-sm"
            >
              Choose Photo or PDF
            </button>
          </div>
        </div>
      ) : loading ? (
        <div className="p-16 text-center text-slate-500 text-sm">
          <div className="w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto mb-3" />
          Processing crisp B&amp;W Xerox preview...
        </div>
      ) : preview ? (
        <div className="relative">
          {splitMode === 'side_by_side' ? (
            <div className="grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-slate-200">
              <div className="p-4 bg-slate-100/70">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[11px] font-bold text-slate-600 uppercase">
                    {t.beforeLabel}
                  </span>
                </div>
                <div className="overflow-auto max-h-[500px] flex justify-center bg-slate-900/5 rounded-lg p-2">
                  <img
                    src={preview.before_image_base64}
                    alt="Original document"
                    style={{ transform: `scale(${zoom})`, transformOrigin: 'top center' }}
                    className="max-h-[460px] object-contain rounded shadow transition-transform"
                  />
                </div>
              </div>

              <div className="p-4 bg-white">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[11px] font-bold text-emerald-700 uppercase">
                    {t.afterLabel}
                  </span>
                  <span className="text-[11px] font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full">
                    -{preview.metrics.estimated_ink_saved_percent}% ink
                  </span>
                </div>
                <div className="overflow-auto max-h-[500px] flex justify-center checker-bg rounded-lg p-2">
                  <img
                    src={preview.after_image_base64}
                    alt="Processed Xerox output"
                    style={{ transform: `scale(${zoom})`, transformOrigin: 'top center' }}
                    className="max-h-[460px] object-contain rounded shadow-md bg-white transition-transform"
                  />
                </div>
              </div>
            </div>
          ) : (
            <div className="p-4 bg-slate-100 flex flex-col items-center">
              <div className="relative w-full max-w-2xl h-[460px] overflow-hidden rounded-lg border border-slate-300 bg-white select-none">
                <img
                  src={preview.after_image_base64}
                  alt="After Xerox"
                  className="absolute inset-0 w-full h-full object-contain"
                />
                <div
                  className="absolute inset-0 overflow-hidden"
                  style={{ clipPath: `inset(0 ${100 - sliderPos}% 0 0)` }}
                >
                  <img
                    src={preview.before_image_base64}
                    alt="Before Xerox"
                    className="w-full h-full object-contain bg-slate-900/5"
                  />
                </div>
                <div
                  className="absolute top-0 bottom-0 w-0.5 bg-blue-600"
                  style={{ left: `${sliderPos}%` }}
                />
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={sliderPos}
                onChange={(e) => setSliderPos(parseInt(e.target.value, 10))}
                className="w-full max-w-md mt-3 accent-blue-600"
              />
            </div>
          )}

          {/* Status Pill */}
          <div className="px-4 py-2.5 bg-slate-900 text-slate-100 text-xs flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              <span>
                {preview.metrics.document_cropped ? 'Auto-cropped • ' : ''}
                {preview.metrics.shadows_removed ? 'Shadows removed • ' : ''}
                {preview.metrics.detected_skew_angle !== 0
                  ? `Deskewed (${preview.metrics.detected_skew_angle}°) • `
                  : ''}
                Optimized Pure B&amp;W A4 ({preview.metrics.page_count} page
                {preview.metrics.page_count > 1 ? 's' : ''})
              </span>
            </div>
            {preview.metrics.warnings.length > 0 && (
              <span className="text-amber-300">{preview.metrics.warnings[0]}</span>
            )}
          </div>
        </div>
      ) : null}
    </div>
  );
};
