import { addToCartAction } from "@/api/actions.ts";
import { Button } from "@/components/ui/button";
import { useAppNavigate } from "@/hooks/useAppNavigate.ts";
import { type Order } from "@/lib/types.ts";
import { timeAgo } from "@/lib/utilities.ts";
import { useCart } from "@/store/CartContext.tsx";
import { ShoppingCart } from "lucide-react";
import { toast } from "react-toastify";
import MiniProductCard from "./MiniProductCard";
import { useI18nContext } from "@/i18n/i18n-react";

// import { userOrdersOptions } from "@/api/queryOptions/userOrdersOptions.ts";
interface Props {
  order: Order;
}

const IndividualOrder = ({ order }: Props) => {
  const { LL, locale } = useI18nContext();

  const orderItems = order.items;

  const { refreshCart, cartCode } = useCart();
  // console.log("🚀 ~ IndividualOrder ~ cartCode:", cartCode);
  const navigate = useAppNavigate();

  const handleRepeatOrder = async () => {
    try {
      toast.loading(LL.profile.toast.moveToCart.loading());
      // toast.loading("Переносим товары в корзину...");

      // Проходим циклом по всем товарам из старого заказа
      for (const item of orderItems) {
        const formData = new FormData();
        formData.set("product_id", String(item.product.id));
        formData.set("cart_code", cartCode);
        // formData.set("quantity", String(item.quantity));

        // Вызываем ваш стандартный экшен добавления в корзину
        await addToCartAction(formData);
      }

      toast.dismiss();
      toast.success(LL.profile.toast.moveToCart.success());
      // toast.success("Товары успешно добавлены в корзину! 🛒");

      refreshCart(); // Обновляем стейт корзины в шапке
      navigate({ to: `/$lang/cart/${cartCode}` });
      // Телепортируем пользователя в корзину
    } catch (error) {
      toast.dismiss();
      toast.error(LL.profile.toast.moveToCart.error());
      // toast.error("Не удалось повторить заказ. Попробуйте вручную.");
    }
  };

  return (
    <div
      className="w-full border border-gray-400 bg-card px-4 pt-4 rounded-lg
      shadow-sm"
    >
      {/* Order Header */}
      <div
        className="w-full bg-card px-4 py-3 rounded-md
        flex items-center justify-between shadow-sm border border-gray-400"
      >
        <p
          className="text-sm sm:text-base font-medium text-primaryDark
          max-2xsm:hidden"
        >
          {LL.profile.orderID()}
          {/* ORDER ID: */}{" "}
          <span className="text-green-600 font-semibold">
            {order.checkout_id.slice(0, 22)}
            {/* {order.stripe_checkout_id.slice(0, 22)} */}
          </span>
        </p>
        <Button
          variant="outline"
          size="icon" // Круглая или квадратная кнопка под иконку в Shadcn
          className="border-myMainColor text-myMainColor hover:bg-myMainColor/10
          rounded-full"
          onClick={handleRepeatOrder}
          title={LL.profile.repeatAll()}
          // title="Повторить заказ целиком"
        >
          <ShoppingCart className="size-4" />
        </Button>
        <small className="text-primaryDark text-xs sm:text-sm">
          {timeAgo(order.created_at, locale)}
        </small>
      </div>

      {/* Order Items */}
      <div className="w-full py-4 flex items-center gap-4 custom-overflow">
        {orderItems &&
          orderItems.map((orderItem) => (
            <MiniProductCard key={orderItem.id} item={orderItem} usedForOrder />
          ))}
      </div>
    </div>
  );
};

export default IndividualOrder;
