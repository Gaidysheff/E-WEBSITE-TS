import { z } from "zod";

const envSchema = z.object({
  VITE_API_URL: z.string().pipe(z.url()),
  VITE_API_FRONTEND_URL: z.string().pipe(z.url()),
  VITE_MY_EMAIL_TO_RECEIVE: z.string().pipe(z.email()),
  VITE_YANDEX_CLIENT_ID: z.string().min(1),
  VITE_VKID_CLIENT_ID: z.string().min(1),
});

const parsed = envSchema.safeParse(import.meta.env);

if (!parsed.success) {
  const details = parsed.error.issues
    .map((issue) => `${issue.path.join(".")}: ${issue.message}`)
    .join("\n");

  if (import.meta.env.DEV) {
    // В dev — падаем сразу с понятной ошибкой
    throw new Error(`Некорректные переменные окружения:\n${details}`);
  }

  // В проде — не валим приложение, но сигнализируем в консоль
  console.error(`Некорректные переменные окружения:\n${details}`);
}

export const env = parsed.success
  ? parsed.data
  : (import.meta.env as z.infer<typeof envSchema>);

// export const env = envSchema.parse(import.meta.env);
