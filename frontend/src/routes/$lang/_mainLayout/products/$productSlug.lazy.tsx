import { createLazyFileRoute, useRouterState } from "@tanstack/react-router";

import { BASE_URL } from "@/api/api.ts";
import CustomerReviews from "@/components/productDetail/CustomerReviews";
import ProductInfo from "@/components/productDetail/ProductInfo";
import ProductSection from "@/components/sectionProduct/ProductSection";
import ReviewCardContainer from "@/components/productDetail/ReviewCardContainer";
import productDetailQueryOptions from "@/api/queryOptions/getProductQueries";
import { useEffect } from "react";
import { useI18nContext } from "@/i18n/i18n-react";
import usePageSEO from "@/hooks/usePageSEO.ts";
import { useSuspenseQuery } from "@tanstack/react-query";

// import { type ProductInDetails } from "@/lib/types.ts";

// interface LoaderData {
//   product: ProductInDetails;
// }

export const Route = createLazyFileRoute(
  "/$lang/_mainLayout/products/$productSlug",
)({
  component: IndividualProductComponent,
});

function IndividualProductComponent() {
  // const { product } = Route.useLoaderData() as LoaderData;

  const { productSlug, lang } = Route.useParams();
  // Мгновенно достаем данные из кэша по ключу
  const { data: product } = useSuspenseQuery(
    productDetailQueryOptions(productSlug, lang),
  );

  const { LL } = useI18nContext();

  const reviews = product.reviews;
  // const [reviews, setReviews] = useState([]);

  const similar_products = product.similar_products;

  const isAuthorized = !!localStorage.getItem("Token");

  const routerState = useRouterState();
  const currentPathname = routerState.location.pathname;

  usePageSEO({
    title: `Eshop | ${product.name}`,
    description: `This page presents the information about ${product.name}`,
  });

  useEffect(() => {}, [product.reviews]);

  return (
    <>
      <>
        <link
          rel="icon"
          type="image/png"
          href="/gift-96x96.png"
          sizes="96x96"
        />
        <link rel="icon" type="image/svg+xml" href="/gift.svg" sizes="any2" />

        <link rel="canonical" href={`${BASE_URL}${currentPathname}`} />
      </>

      <div className="container">
        <ProductInfo product={product} isAuthorized={isAuthorized} />

        <CustomerReviews
          product={product}
          isAuthorized={isAuthorized}
          reviews={reviews}
        />

        {reviews.length > 0 ? (
          <ReviewCardContainer reviews={reviews} product={product} />
        ) : (
          <div className="flex items-center justify-between space-x-4 px-4 pb-10">
            <h4 className="font-semibold text-primaryDark">
              {LL.productSection.noReview()}

              {/* Reviews (0) - there no reviews for the time being. */}
            </h4>
          </div>
        )}

        <ProductSection
          // title="Products from the same category"
          title={`${LL.productSection.titleRelated()}`}
          similar_products={similar_products}
          detailPage
          // loadingFromDetailPage={false}
        />
      </div>
    </>
  );
}
