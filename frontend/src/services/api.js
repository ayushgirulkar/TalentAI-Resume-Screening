
const API_BASE_URL = "http://127.0.0.1:8000";


// ==========================================
// AUTHENTICATION HEADER
// ==========================================

function getAuthHeaders() {
  const token = localStorage.getItem("access_token");

  return token
    ? {
        Authorization: `Bearer ${token}`,
      }
    : {};
}


// ==========================================
// AUTHENTICATION APIs
// ==========================================

// HR SIGNUP

export async function signupHR(fullName, email, password) {
  const response = await fetch(
    `${API_BASE_URL}/api/auth/signup`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        full_name: fullName,
        email: email,
        password: password,
      }),
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Registration failed");
  }

  // Save JWT token and HR details
  localStorage.setItem("access_token", data.access_token);
  localStorage.setItem("hr_user", JSON.stringify(data.user));

  return data;
}


// HR LOGIN

export async function loginHR(email, password) {
  const response = await fetch(
    `${API_BASE_URL}/api/auth/login`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email: email,
        password: password,
      }),
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Login failed");
  }

  // Save JWT token and HR details
  localStorage.setItem("access_token", data.access_token);
  localStorage.setItem("hr_user", JSON.stringify(data.user));

  return data;
}


// GET LOGGED-IN HR PROFILE

export async function getMyProfile() {
  const response = await fetch(
    `${API_BASE_URL}/api/auth/me`,
    {
      method: "GET",
      headers: getAuthHeaders(),
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Unable to fetch HR profile");
  }

  // Update saved HR details
  localStorage.setItem("hr_user", JSON.stringify(data));

  return data;
}


// HR LOGOUT

export function logoutHR() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("hr_user");
}


// ==========================================
// RESUME SCREENING API
// ==========================================

export async function screenResumes(jobDescription, files) {

  const formData = new FormData();

  formData.append("job_description", jobDescription);

  files.forEach((file) => {
    formData.append("files", file);
  });

  const response = await fetch(
    `${API_BASE_URL}/api/screening/start`,
    {
      method: "POST",

      // Send JWT authentication token
      headers: getAuthHeaders(),

      // Do not manually set Content-Type for FormData
      body: formData,
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Resume screening failed");
  }

  return data;
}


// ==========================================
// CANDIDATES API
// ==========================================

export async function getCandidates() {

  const response = await fetch(
    `${API_BASE_URL}/api/candidates`,
    {
      method: "GET",

      // Send JWT authentication token
      headers: getAuthHeaders(),
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Unable to fetch candidates");
  }

  return data;
}
