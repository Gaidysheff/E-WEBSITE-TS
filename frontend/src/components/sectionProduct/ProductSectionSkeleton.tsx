import ProductCardSkeleton from "@/components/sectionProduct/ProductCardSkeleton";
import Skeleton from "react-loading-skeleton";

type Props = {
  cards: number;
};

const ProductSectionSkeleton = ({ cards }: Props) => {
  return (
    <section>
      <div className="container">
        <div className="mx-auto py-10">
          <div className="py-9 flex justify-center">
            <Skeleton width={300} height={40} />
          </div>
          <div className="flex-center flex-wrap gap-6 mb-20">
            <ProductCardSkeleton cards={cards} />
          </div>
        </div>
      </div>
    </section>
  );
};

export default ProductSectionSkeleton;
