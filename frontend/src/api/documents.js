import { PAGE_MAX } from "../constants";
import { request } from "./client";

// Uploaded files (admin only)
export const listDocuments = (token) => request(`/documents?limit=${PAGE_MAX}`, { token });
