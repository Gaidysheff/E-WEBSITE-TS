import Error from "@/components/error/Error.tsx";
import { PRODUCT_SEARCH_URL } from "@/api/endpoints.ts";
import SearchSkeleton from "@/components/search/SearchSkeleton.tsx";
import { createFileRoute } from "@tanstack/react-router";
import { publicApi } from "@/api/api.ts";
import { toast } from "react-toastify";
import { useEffect } from "react";
import { useI18nContext } from "@/i18n/i18n-react";

// Выносим в отдельный компонент для чистоты и соблюдения правил хуков React
const RouteErrorComponent = () => {
  const { LL } = useI18nContext();

  useEffect(() => {
    // Безопасно достаем перевод с запасным текстом на случай сбоя самого i18n
    const errorMessage = LL?.toast?.error
      ? LL.toast.error()
      : "Something went wrong";
    toast.error(errorMessage);
  }, [LL]);

  return <Error />;
};

export const Route = createFileRoute("/_search/search")({
  validateSearch: (search) => {
    return {
      query: (search.query as string) || "",
    };
  },

  loaderDeps: ({ search: { query } }) => ({ query }),

  loader: async ({ deps: { query } }) => {
    // ---------- Loading Delay ----------
    // await new Promise((resolve) => setTimeout(resolve, 2000));

    // ---------- Product Search ----------
    try {
      const response = await publicApi.get(`${PRODUCT_SEARCH_URL}${query}`);
      return {
        searchedProducts: response.data,
      };
    } catch (error: any) {
      throw error;
    }
  },

  pendingComponent: () => <SearchSkeleton />,

  errorComponent: RouteErrorComponent,

  // errorComponent: () => {
  //   toast.error("Something went wrong");
  //   return <Error />;
  // },
});
