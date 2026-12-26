/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_URL: string;
  readonly VITE_API_FRONTEND_URL: string;
  readonly VITE_MY_EMAIL_TO_RECEIVE: string;
  readonly VITE_YANDEX_CLIENT_ID: string;
  readonly VITE_VKID_CLIENT_ID: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
