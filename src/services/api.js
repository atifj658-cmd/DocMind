
const API_BASE_URL = "http://127.0.0.1:8000";

// Backend se GET request bhejne ke liye reusable function
export async function apiGet(endpoint) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`);

  if (!response.ok) {
    throw new Error(`API Error: ${response.status}`);
  }

  return response.json();
}
