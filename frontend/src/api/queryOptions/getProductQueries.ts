import { PRODUCT_DETAIL_PAGE_URL } from "@/api/endpoints.ts";
import { type ProductInDetails } from "@/lib/types.ts";
import { publicApi } from "@/api/api.ts";
import { queryOptions } from "@tanstack/react-query";

const productDetailQueryOptions = (productSlug: string, locale: string) =>
  queryOptions({
    queryKey: ["product-detail", productSlug, locale],
    queryFn: async () => {
      // ---------- Loading Delay ----------
      // await new Promise((resolve) => setTimeout(resolve, 5000));
      const response = await publicApi.get<ProductInDetails>(
        `${PRODUCT_DETAIL_PAGE_URL}${productSlug}`,
      );
      return response.data;
    },
    staleTime: 1000 * 60 * 5, // Кэшируем на 5 минут
  });

export default productDetailQueryOptions;
