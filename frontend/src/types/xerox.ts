export type InkMode = 'ink_saver' | 'standard' | 'high_contrast' | 'grayscale_photo';
export type PageLayout = 'a4_single' | 'id_card_2in1' | 'two_up' | 'four_up';
export type OutputFormat = 'pdf' | 'png';
export type TabMode = 'convert' | 'id_card' | 'binder' | 'note_cleaner';
export type Language = 'en' | 'hi' | 'mr';

export interface CropBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface ProcessingOptions {
  auto_document_detect: boolean;
  pure_white_background: boolean;
  perspective_deskew: boolean;
  anti_blur_sharpen: boolean;
  shadow_crease_remover: boolean;
  ink_mode: InkMode;
  contrast_boost: number;
  brightness_offset: number;
  rotation_degrees: number;
  page_layout: PageLayout;
  hole_punch_margin: boolean;
  output_format: OutputFormat;
  crop: CropBox | null;
}

export interface PreviewMetrics {
  page_count: number;
  detected_skew_angle: number;
  shadows_removed: boolean;
  document_cropped: boolean;
  estimated_ink_saved_percent: number;
  output_size_bytes: number;
  warnings: string[];
}

export interface PreviewResponse {
  before_image_base64: string;
  after_image_base64: string;
  metrics: PreviewMetrics;
}

export interface ApiErrorPayload {
  error?: {
    code?: string;
    message?: string;
    request_id?: string;
  };
}
