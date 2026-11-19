import {
  CATEGORY_DETAIL_PAGE_URL,
  CATEGORY_LIST_URL,
} from "@/api/endpoints.ts";

import CategoryPageSkeleton from "@/components/category/CategoryPageSkeleton.tsx";
import Error from "@/components/error/Error.tsx";
import Error404notFound from "@/components/error/Error404notFound.tsx";

import { publicApi } from "@/api/api.ts";
import { createFileRoute } from "@tanstack/react-router";
import { toast } from "react-toastify";
import { type Category, type CategoryWithProducts } from "@/lib/types.ts";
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

export const Route = createFileRoute(
  "/$lang/_mainLayout/categories/$categoryId",
)({
  loader: async ({ params: { categoryId } }) => {
    // ---------- Loading Delay ----------
    // await new Promise((resolve) => setTimeout(resolve, 5000));
    const responseCategory = await publicApi.get<CategoryWithProducts>(
      `${CATEGORY_DETAIL_PAGE_URL}${categoryId}`,
    );

    const statusCodeResponseCategory =
      (responseCategory && responseCategory.status) || 0;

    const responseListOfCategories =
      await publicApi.get<Category[]>(CATEGORY_LIST_URL);

    if (
      statusCodeResponseCategory !== 200 ||
      responseListOfCategories.status !== 200
    ) {
      throw Error();
    }

    return {
      selectedCategory: responseCategory.data,
      categories: responseListOfCategories.data,
    };
  },

  pendingComponent: () => <CategoryPageSkeleton />,

  errorComponent: RouteErrorComponent,

  // errorComponent: () => {
  //   toast.error("Something went wrong");
  //   return <Error404notFound />;
  // },
});
