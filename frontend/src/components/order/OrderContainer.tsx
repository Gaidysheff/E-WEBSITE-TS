import IndividualOrder from "./IndividualOrder";
import { PackageSearch } from "lucide-react";
import { Spinner } from "@/components/ui/spinner";
import getOrdersOptions from "@/api/queryOptions/getOrdersOptions.ts";
import { toast } from "react-toastify";
import { useI18nContext } from "@/i18n/i18n-react";
import { useQuery } from "@tanstack/react-query";
import { useUser } from "@/store/UserContext.tsx";

const OrderContainer = () => {
  const { LL } = useI18nContext();

  const { user } = useUser();
  const email = typeof user === "undefined" ? "" : user.email;

  const { data: orders, error, isPending } = useQuery(getOrdersOptions(email));

  if (error) {
    toast.error(LL.profile.toast.orderContainer.error());
    // toast.error("An unknown error occured");
  }

  if (!orders || orders.length == 0) {
    return (
      <div className="w-full py-20 px-6 text-center bg-gray-50 rounded-lg">
        <div className="flex flex-col items-center space-y-4">
          <div className="bg-white p-4 rounded-full shadow">
            <PackageSearch className="w-10 h-10 text-gray-400" />
          </div>
          <div className="text-2xl font-semibold text-gray-700">
            {LL.profile.ordersNoYet()}
            {/* No Orders Yet */}
          </div>
          <p className="text-gray-500 max-w-md">
            {LL.profile.ordersEmptyText()}
            {/* It looks like you haven't placed any orders yet. When you do,
            they'll appear here. */}
          </p>
        </div>
      </div>
    );
  }

  return (
    <div
      className="w-full h-[320px] sm:h-[440px] overflow-y-auto space-y-6
      rounded-md bg-card"
    >
      {isPending && <Spinner className="size-30 text-myMainColor mx-auto" />}
      {orders &&
        orders.map((order) => <IndividualOrder key={order.id} order={order} />)}
    </div>
  );
};

export default OrderContainer;
