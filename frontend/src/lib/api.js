const BASE_URL = "http://localhost:8000/api/v1";

class ApiError extends Error {
  constructor(status, message, data) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

/**
 * Generic API request wrapper
 */
async function fetchApi(endpoint, options = {}) {
  const url = `${BASE_URL}${endpoint}`;
  const token = localStorage.getItem("token");
  
  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const config = {
    ...options,
    headers,
  };

  if (config.body && typeof config.body === "object") {
    config.body = JSON.stringify(config.body);
  }

  try {
    const response = await fetch(url, config);
    
    // Auto-logout on 401 Unauthorized
    if (response.status === 401) {
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      window.dispatchEvent(new Event("auth-expired"));
    }

    if (response.status === 204) {
      return null;
    }

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      throw new ApiError(
        response.status,
        data?.detail || "An error occurred",
        data
      );
    }

    return data;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new Error("Network error. Please check your connection.");
  }
}

export const api = {
  get: (endpoint, options) => fetchApi(endpoint, { ...options, method: "GET" }),
  post: (endpoint, body, options) => fetchApi(endpoint, { ...options, method: "POST", body }),
  patch: (endpoint, body, options) => fetchApi(endpoint, { ...options, method: "PATCH", body }),
  put: (endpoint, body, options) => fetchApi(endpoint, { ...options, method: "PUT", body }),
  delete: (endpoint, options) => fetchApi(endpoint, { ...options, method: "DELETE" }),
};
