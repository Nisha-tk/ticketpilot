// Longest title the backend accepts
export const TITLE_MAX_LENGTH = 255;

// Labels for the backend's ticket statuses
export const STATUS_LABELS = {
  open: "Open",
  escalated: "Escalated",
  in_progress: "In progress",
  resolved: "Resolved",
  closed: "Closed",
};

// Most rows one request may return
export const PAGE_MAX = 100;

// The backend's limits for a new person
export const EMAIL_MAX_LENGTH = 255;
export const NAME_MAX_LENGTH = 100;
export const PASSWORD_MIN_LENGTH = 8;
