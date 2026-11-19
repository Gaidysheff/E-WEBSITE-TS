import { z } from "zod";

export const addressSchema = z.object({
  street: z.string().min(3, "address.streetTooShort"),
  house: z.string().min(1, "address.fieldRequired"),
  apartment: z.string(),
  city: z.string().min(2, "address.cityTooShort"),
  zip: z
    .string()
    .regex(/^\d{6}$/, "address.zipDigitsOnly") // Строго 6 цифр
    .or(z.literal("")), // ИЛИ разрешаем пустую строку
  region: z.string(),
  state: z.string().min(2, "address.stateTooShort"),
});

export type AddressFormValues = z.infer<typeof addressSchema>;
