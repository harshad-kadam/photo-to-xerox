import React, { useEffect, useRef, useState } from 'react';
import {
  exportBinderPdf,
  exportConvertedDocument,
  exportIdCard2In1,
  fetchPreview,
} from './api/client';
import { BinderWorkspace } from './components/BinderWorkspace';
import { ExportPanel } from './components/ExportPanel';
import { Header } from './components/Header';
import { IdCardWorkspace } from './components/IdCardWorkspace';
import { PreviewWorkspace } from './components/PreviewWorkspace';
import { Sidebar } from './components/Sidebar';
import { Language, OutputFormat, PreviewResponse, ProcessingOptions, TabMode } from './types/xerox';

const DEFAULT_OPTIONS: ProcessingOptions = {
  auto_document_detect: true,
  pure_white_background: true,
  perspective_deskew: true,
  anti_blur_sharpen: true,
  shadow_crease_remover: true,
  ink_mode: 'standard',
  contrast_boost: 1.0,
  brightness_offset: 0,
  rotation_degrees: 0,
  page_layout: 'a4_single',
  hole_punch_margin: false,
  output_format: 'pdf',
  crop: null,
};

function triggerBlobDownload(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export function App() {
  const [language, setLanguage] = useState<Language>('en');
  const [activeTab, setActiveTab] = useState<TabMode>('convert');
  const [options, setOptions] = useState<ProcessingOptions>(DEFAULT_OPTIONS);

  const [singleFile, setSingleFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<PreviewResponse | null>(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [idFront, setIdFront] = useState<File | null>(null);
  const [idBack, setIdBack] = useState<File | null>(null);
  const [binderFiles, setBinderFiles] = useState<File[]>([]);
  const [exporting, setExporting] = useState(false);

  const hiddenPickerRef = useRef<HTMLInputElement>(null);

  const handleTabChange = (tab: TabMode) => {
    setActiveTab(tab);
    setError(null);
    if (tab === 'note_cleaner') {
      setOptions((prev) => ({
        ...prev,
        ink_mode: 'high_contrast',
        shadow_crease_remover: true,
        pure_white_background: true,
        anti_blur_sharpen: true,
      }));
    } else if (tab === 'id_card') {
      setOptions((prev) => ({
        ...prev,
        ink_mode: 'grayscale_photo',
        page_layout: 'id_card_2in1',
      }));
    }
  };

  useEffect(() => {
    if (!singleFile || (activeTab !== 'convert' && activeTab !== 'note_cleaner')) {
      return;
    }
    let cancelled = false;
    const timer = setTimeout(async () => {
      setPreviewLoading(true);
      setError(null);
      try {
        const res = await fetchPreview(singleFile, options);
        if (!cancelled) {
          setPreview(res);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : 'Preview failed');
        }
      } finally {
        if (!cancelled) {
          setPreviewLoading(false);
        }
      }
    }, 250);

    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [singleFile, options, activeTab]);

  const runExport = async (format: OutputFormat, shareWhatsapp: boolean) => {
    setExporting(true);
    setError(null);
    try {
      let result: { blob: Blob; filename: string; inkSaved: string };
      if (activeTab === 'id_card') {
        if (!idFront || !idBack) {
          throw new Error('Please upload both Front and Back ID card photos.');
        }
        result = await exportIdCard2In1(idFront, idBack, options);
      } else if (activeTab === 'binder') {
        if (binderFiles.length === 0) {
          throw new Error('Please add at least one photo or PDF to the binder.');
        }
        result = await exportBinderPdf(binderFiles, options);
      } else {
        if (!singleFile) {
          throw new Error('Please upload a photo or PDF first.');
        }
        result = await exportConvertedDocument(singleFile, {
          ...options,
          output_format: format,
        });
      }

      if (shareWhatsapp && navigator.share) {
        const shareFile = new File([result.blob], result.filename, { type: result.blob.type });
        if (navigator.canShare && navigator.canShare({ files: [shareFile] })) {
          await navigator.share({
            title: 'Print-Ready Xerox PDF',
            text: 'Prepared with XeroxPrep AI (B&W A4 Print-Ready)',
            files: [shareFile],
          });
          return;
        }
      }

      triggerBlobDownload(result.blob, result.filename);
      if (shareWhatsapp) {
        const msg = encodeURIComponent(
          `Hello! I am sending my print-ready B&W A4 Xerox file (${result.filename}) for printing.`,
        );
        window.open(`https://wa.me/?text=${msg}`, '_blank', 'noopener,noreferrer');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Export failed');
    } finally {
      setExporting(false);
    }
  };

  const canExport =
    activeTab === 'id_card'
      ? Boolean(idFront && idBack)
      : activeTab === 'binder'
        ? binderFiles.length > 0
        : Boolean(singleFile);

  return (
    <div className="min-h-screen flex flex-col bg-slate-100">
      <Header
        language={language}
        onLanguageChange={setLanguage}
        activeTab={activeTab}
        onTabChange={handleTabChange}
      />

      <main className="flex-1 max-w-[1440px] w-full mx-auto px-4 sm:px-6 py-5 flex flex-col lg:flex-row gap-5 items-start">
        <Sidebar
          language={language}
          options={options}
          onChange={setOptions}
          onFileSelected={(file) => {
            setSingleFile(file);
            if (activeTab === 'id_card' || activeTab === 'binder') {
              setActiveTab('convert');
            }
          }}
          onBatchFilesSelected={(files) => {
            setBinderFiles((prev) => [...prev, ...files]);
            setActiveTab('binder');
          }}
          batchCount={binderFiles.length}
        />

        <section className="flex-1 w-full space-y-4">
          {(activeTab === 'convert' || activeTab === 'note_cleaner') && (
            <PreviewWorkspace
              language={language}
              preview={preview}
              loading={previewLoading}
              error={error}
              options={options}
              onOptionsChange={setOptions}
              onReset={() => setOptions(DEFAULT_OPTIONS)}
              onSelectFileClick={() => hiddenPickerRef.current?.click()}
            />
          )}

          {activeTab === 'id_card' && (
            <>
              {error && (
                <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs">
                  {error}
                </div>
              )}
              <IdCardWorkspace
                frontFile={idFront}
                backFile={idBack}
                onFrontChange={setIdFront}
                onBackChange={setIdBack}
              />
            </>
          )}

          {activeTab === 'binder' && (
            <>
              {error && (
                <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs">
                  {error}
                </div>
              )}
              <BinderWorkspace files={binderFiles} onChange={setBinderFiles} />
            </>
          )}

          <ExportPanel
            language={language}
            exporting={exporting}
            disabled={!canExport}
            estimatedInkSaved={preview?.metrics.estimated_ink_saved_percent}
            outputSizeBytes={preview?.metrics.output_size_bytes}
            allowPngExport={activeTab === 'convert' || activeTab === 'note_cleaner'}
            onExportPdf={() => runExport('pdf', false)}
            onExportPng={() => runExport('png', false)}
            onShareWhatsapp={() => runExport('pdf', true)}
          />
        </section>
      </main>

      <input
        ref={hiddenPickerRef}
        type="file"
        accept="image/jpeg,image/png,image/webp,application/pdf"
        className="hidden"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) setSingleFile(f);
        }}
      />
    </div>
  );
}

export default App;
