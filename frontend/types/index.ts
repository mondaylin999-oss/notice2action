export type Language = "en" | "my";

export type User = {
  id: string;
  email: string;
  full_name: string;
  preferred_language: Language;
  timezone: string;
  created_at: string;
};

export type Profile = {
  education_level?: string | null;
  academic_year?: string | null;
  field_of_study?: string | null;
  country?: string | null;
  age?: number | null;
  gpa?: number | null;
  other_qualifications?: string | null;
};

export type DocumentItem = {
  id: string;
  title: string;
  original_filename: string;
  file_type: string;
  file_size: number;
  category: string;
  processing_status: string;
  processing_error?: string | null;
  page_count: number;
  analysis_mode: string;
  uploaded_at: string;
  action_count: number;
  pages?: { page_number: number; extracted_text: string }[];
};

export type ExtractedField = {
  value: unknown;
  source_page?: number | null;
  evidence?: string | null;
  confidence?: string;
  verification_status?: string;
};

export type Analysis = {
  id: string;
  document_id: string;
  summary?: string | null;
  detailed_summary?: string | null;
  main_purpose?: string | null;
  important_information?: unknown[] | null;
  target_audience?: string | null;
  key_announcements?: unknown[] | null;
  structured_information?: Record<string, ExtractedField> | null;
  missing_information?: string[] | null;
  eligibility_report?: EligibilityReport | null;
  analysis_status: string;
  analysis_mode: string;
  output_language: string;
  created_at: string;
};

export type ActionItem = {
  id: string;
  document_id?: string | null;
  title: string;
  description?: string | null;
  priority: "critical" | "high" | "medium" | "low";
  status: "pending" | "in_progress" | "completed";
  deadline?: string | null;
  source_page?: number | null;
  source_excerpt?: string | null;
  category?: string | null;
  is_custom: boolean;
  created_at: string;
};

export type DeadlineItem = {
  id: string;
  document_id?: string | null;
  title: string;
  description?: string | null;
  deadline_date?: string | null;
  deadline_type: string;
  source_page?: number | null;
  source_excerpt?: string | null;
  status: string;
  is_ambiguous: boolean;
  is_urgent: boolean;
  created_at: string;
  document_title?: string | null;
  countdown_days?: number | null;
};

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: { page_number: number; excerpt: string; score?: number }[] | null;
  analysis_mode: string;
  created_at: string;
};

export type EligibilityReport = {
  result: string;
  explanation: string;
  conditions: { name: string; profile_value?: unknown; status: string; evidence?: string }[];
  disclaimer: string;
};

export type DashboardData = {
  totals: {
    documents: number;
    analyzed: number;
    pending_actions: number;
    completed_actions: number;
    upcoming_deadlines: number;
  };
  recent_documents: {
    id: string;
    title: string;
    category: string;
    uploaded_at: string;
    processing_status: string;
    action_count: number;
    analysis_mode: string;
  }[];
  upcoming_deadlines: {
    id: string;
    title: string;
    deadline_date: string;
    document_title?: string | null;
    is_urgent: boolean;
    source_page?: number | null;
  }[];
  action_progress: { completed: number; pending: number };
  activity: { id: string; activity_type: string; message: string; created_at: string }[];
};

export type NotificationItem = {
  id: string;
  title: string;
  body: string;
  is_read: boolean;
  created_at: string;
};
