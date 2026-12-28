// Backend address
const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

// Error with the backend's message and code
export class ApiError extends Error {
  constructor(message, code, details, status) {
    super(message);
    Object.assign(this, { code, details, status });
  }
}

// The one function that calls the backend
export async function request(path, { method = "GET", body, token } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;

  const isForm = body instanceof FormData;
  if (body && !isForm) headers["Content-Type"] = "application/json";

  let response;
  let result;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      method, headers, body: isForm ? body : body && JSON.stringify(body),
    });
    result = await response.json();
  } catch {
    throw new ApiError("Cannot reach the server", "NETWORK_ERROR", null, 0);
  }

  if (!response.ok || result.error) {
    throw new ApiError(result.message, result.error?.code, result.error?.details, response.status);
  }
  return { message: result.message, data: result.data };
}