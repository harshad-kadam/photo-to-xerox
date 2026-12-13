import { ApiErrorPayload, PreviewResponse, ProcessingOptions } from '../types/xerox';

async function parseErrorMessage(res: Response): Promise<string> {
  try {
    const data = (await res.json()) as ApiErrorPayload;
    if (data?.error?.message) {
      return data.error.message;
    }
  } catch {
    // ignore JSON parse failure
  }
  return `Request failed with status ${res.status}`;
}

export async function fetchPreview(
  file: File,
  options: ProcessingOptions,
): Promise<PreviewResponse> {
  const form = new FormData();
  form.append('file', file);
  form.append('options', JSON.stringify(options));

  const res = await fetch('/api/v1/xerox/preview', {
    method: 'POST',
    body: form,
  });
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  return (await res.json()) as PreviewResponse;
}

export async function exportConvertedDocument(
  file: File,
  options: ProcessingOptions,
): Promise<{ blob: Blob; filename: string; inkSaved: string }> {
  const form = new FormData();
  form.append('file', file);
  form.append('options', JSON.stringify(options));

  const res = await fetch('/api/v1/xerox/convert', {
    method: 'POST',
    body: form,
  });
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  const blob = await res.blob();
  const disposition = res.headers.get('Content-Disposition') || '';
  const match = disposition.match(/filename="([^"]+)"/);
  const filename = match ? match[1] : `xerox_output.${options.output_format}`;
  const inkSaved = res.headers.get('X-Ink-Saved-Percent') || '0';
  return { blob, filename, inkSaved };
}

export async function exportIdCard2In1(
  front: File,
  back: File,
  options: ProcessingOptions,
): Promise<{ blob: Blob; filename: string; inkSaved: string }> {
  const form = new FormData();
  form.append('front', front);
  form.append('back', back);
  form.append('options', JSON.stringify(options));

  const res = await fetch('/api/v1/xerox/id-card', {
    method: 'POST',
    body: form,
  });
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  const blob = await res.blob();
  const inkSaved = res.headers.get('X-Ink-Saved-Percent') || '0';
  return { blob, filename: 'id_card_2in1_xerox_a4.pdf', inkSaved };
}

export async function exportBinderPdf(
  files: File[],
  options: ProcessingOptions,
): Promise<{ blob: Blob; filename: string; inkSaved: string }> {
  const form = new FormData();
  for (const file of files) {
    form.append('files', file);
  }
  form.append('options', JSON.stringify(options));

  const res = await fetch('/api/v1/xerox/binder', {
    method: 'POST',
    body: form,
  });
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  const blob = await res.blob();
  const inkSaved = res.headers.get('X-Ink-Saved-Percent') || '0';
  return { blob, filename: 'xerox_binder_a4.pdf', inkSaved };
}
