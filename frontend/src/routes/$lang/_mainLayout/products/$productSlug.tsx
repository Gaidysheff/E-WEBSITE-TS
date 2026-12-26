import CustomerReviewsSkeleton from "@/components/productDetail/CustomerReviewsSkeleton.tsx";
import Error from "@/components/error/Error.tsx";
import ProductInfoSkeleton from "@/components/productDetail/ProductInfoSkeleton.tsx";
import ProductSectionSkeleton from "@/components/sectionProduct/ProductSectionSkeleton";
import ReviewCardContainerSkeleton from "@/components/productDetail/ReviewCardContainerSkeleton.tsx";
import { createFileRoute } from "@tanstack/react-router";
import productDetailQueryOptions from "@/api/queryOptions/getProductQueries";
import { toast } from "react-toastify";
import { useEffect } from "react";
import { useI18nContext } from "@/i18n/i18n-react";

// import ProductSection from "@/components/sectionProduct/ProductSection";

// import { type ProductInDetails } from "@/lib/types.ts";
// import { PRODUCT_DETAIL_PAGE_URL } from "@/api/endpoints.ts";
// import { publicApi } from "@/api/api.ts";

const ProductDetailPending = () => (
  <>
    <ProductInfoSkeleton />
    <CustomerReviewsSkeleton />
    <ReviewCardContainerSkeleton />
    <ProductSectionSkeleton cards={5} />
    {/* <ProductSection detailPage loadingFromDetailPage={true} /> */}
  </>
);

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
  "/$lang/_mainLayout/products/$productSlug",
)({
  // loader: async ({ params: { productSlug } }) => {
  //   // ---------- Loading Delay ----------
  //   // await new Promise((resolve) => setTimeout(resolve, 5000));
  //   try {
  //     const response = await publicApi.get<ProductInDetails>(
  //       `${PRODUCT_DETAIL_PAGE_URL}${productSlug}`,
  //     );
  //     return {
  //       product: response.data,
  //     };
  //   } catch (error) {
  //     throw error;
  //   }
  // },

  loader: ({ context: { queryClient }, params: { productSlug, lang } }) =>
    queryClient.ensureQueryData(productDetailQueryOptions(productSlug, lang)),

  pendingComponent: ProductDetailPending,

  // pendingComponent: () => (
  //   <>
  //     <ProductInfoSkeleton />
  //     <CustomerReviewsSkeleton />
  //     <ReviewCardContainerSkeleton />
  //     <ProductSection detailPage loadingFromDetailPage={true} />
  //   </>
  // ),

  errorComponent: RouteErrorComponent,

  // errorComponent: () => {
  //   toast.error("Something went wrong");
  //   return <Error />;
  // },
});
