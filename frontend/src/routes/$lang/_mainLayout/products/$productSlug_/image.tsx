import { BASE_URL } from "@/api/api.ts";
import ImageMagnifier from "@/components/imageMagnifier/ImageMagnifier";
import { createFileRoute } from "@tanstack/react-router";
import productDetailQueryOptions from "@/api/queryOptions/getProductQueries";
import { useSuspenseQuery } from "@tanstack/react-query";

// import { type QueryClient } from "@tanstack/react-query";
// import { queryClient } from "@/api/queryClient";

// 1. Описываем тип контекста для всех роутов приложения
// export interface RouterContext {
//   queryClient: QueryClient;
// }

export const Route = createFileRoute(
  "/$lang/_mainLayout/products/$productSlug_/image",
)({
  // Гарантируем наличие данных в кэше перед рендером

  loader: ({ context: { queryClient }, params: { productSlug } }) =>
    // loader: ({ params: { productSlug } }) =>
    queryClient.ensureQueryData(productDetailQueryOptions(productSlug)),
  component: ProductImagePage,
});

function ProductImagePage() {
  const { productSlug } = Route.useParams();
  // Мгновенно достаем данные из кэша по ключу
  const { data: product } = useSuspenseQuery(
    productDetailQueryOptions(productSlug),
  );
  return (
    <ImageMagnifier
      src={`${BASE_URL}${product.image}`}
      alt={product.name}
      zoomLevel={3.0}
      className="w-full h-[80vh] flex flex-col items-center"
    />
  );
}
