
import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

const ACCESS_TOKEN_KEY =
  import.meta.env.VITE_ACCESS_TOKEN_KEY || "accessToken";

const REFRESH_TOKEN_KEY =
  import.meta.env.VITE_REFRESH_TOKEN_KEY || "refreshToken";

const REFRESH_PATH =
  import.meta.env.VITE_AUTH_REFRESH_PATH || "/auth/token/refresh/";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    "Content-Type": "application/json",
  },
});

let refreshPromise = null;


export function getAccessToken() {
  return sessionStorage.getItem(ACCESS_TOKEN_KEY);
}


export function getRefreshToken() {
  return sessionStorage.getItem(REFRESH_TOKEN_KEY);
}


export function saveTokens(access, refresh) {
  if (!access || !refresh) {
    throw new Error("Both access and refresh tokens are required.");
  }

  sessionStorage.setItem(ACCESS_TOKEN_KEY, access);
  sessionStorage.setItem(REFRESH_TOKEN_KEY, refresh);
}


export function clearTokens() {
  sessionStorage.removeItem(ACCESS_TOKEN_KEY);
  sessionStorage.removeItem(REFRESH_TOKEN_KEY);
}


function clearLegacyTokens() {
  // Remove tokens stored by the previous implementation.
  // These old keys are no longer used for authentication.
  [
    "accessToken",
    "refreshToken",
    "access",
    "refresh",
  ].forEach((key) => {
    localStorage.removeItem(key);
  });
}

clearLegacyTokens();


function notifySessionExpired() {
  window.dispatchEvent(
    new Event("auth:session-expired")
  );
}


api.interceptors.request.use(
  (config) => {
    const token = getAccessToken();

    if (token) {
      config.headers = config.headers || {};
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);


api.interceptors.response.use(
  (response) => response,

  async (error) => {
    const originalRequest = error.config;

    if (
      error.response?.status !== 401 ||
      !originalRequest ||
      originalRequest._retry
    ) {
      return Promise.reject(error);
    }

    const requestUrl = originalRequest.url || "";

    // Do not attempt token refresh for login or refresh requests.
    if (
      requestUrl.includes("/auth/login/") ||
      requestUrl.includes(REFRESH_PATH)
    ) {
      return Promise.reject(error);
    }

    const refreshToken = getRefreshToken();

    if (!refreshToken) {
      clearTokens();
      notifySessionExpired();

      return Promise.reject(error);
    }

    originalRequest._retry = true;

    try {
      if (!refreshPromise) {
        refreshPromise = axios
          .post(
            `${API_BASE_URL}${REFRESH_PATH}`,
            {
              refresh: refreshToken,
            },
            {
              timeout: 15000,
              headers: {
                "Content-Type": "application/json",
              },
            }
          )
          .then((response) => {
            const newAccessToken = response.data.access;
            const newRefreshToken = response.data.refresh;

            if (!newAccessToken) {
              throw new Error(
                "The refresh response did not contain an access token."
              );
            }

            sessionStorage.setItem(
              ACCESS_TOKEN_KEY,
              newAccessToken
            );

            if (newRefreshToken) {
              sessionStorage.setItem(
                REFRESH_TOKEN_KEY,
                newRefreshToken
              );
            }

            return newAccessToken;
          })
          .finally(() => {
            refreshPromise = null;
          });
      }

      const newAccessToken = await refreshPromise;

      originalRequest.headers =
        originalRequest.headers || {};

      originalRequest.headers.Authorization =
        `Bearer ${newAccessToken}`;

      return api(originalRequest);

    } catch (refreshError) {
      clearTokens();
      notifySessionExpired();

      return Promise.reject(refreshError);
    }
  }
);


export default api;
