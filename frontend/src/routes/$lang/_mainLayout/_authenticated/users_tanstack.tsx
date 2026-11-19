import { createFileRoute } from "@tanstack/react-router";
import { toast } from "react-toastify";
import { type User } from "@/lib/types.ts";
import { USERS_URL } from "@/api/endpoints";
import Error from "@/components/error/Error";
import privateApi from "@/api/api.ts";
import { useI18nContext } from "@/i18n/i18n-react";
import { useEffect } from "react";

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
  "/$lang/_mainLayout/_authenticated/users_tanstack",
)({
  // component: UsersPage,

  loader: async () => {
    // ---------- Loading Delay ----------
    // await new Promise((resolve) => setTimeout(resolve, 5000));
    const response = await privateApi.get<Array<User>>(USERS_URL);

    return {
      users: response.data,
    };
  },

  pendingComponent: () => <p>Loading data...</p>,

  errorComponent: RouteErrorComponent,

  // errorComponent: () => {
  //   const { LL } = useI18nContext();
  //   toast.error(LL.toast.error());
  //   // toast.error("Something went wrong");
  //   return <Error />;
  // },
});

// export function UsersPage() {
//   const { users } = Route.useLoaderData();
//   return (
//     <div>
//       {users.map((item: User, index: number) => (
//         <div key={index} className="my-5">
//           <div> ID: {item.id}</div>
//           <div> Email: {item.email} </div>
//         </div>
//       ))}
//     </div>
//   );
// }
