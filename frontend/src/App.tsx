import { RouterProvider, createRouter } from "@tanstack/react-router";

import Error404notFound from "@/components/error/Error404notFound.tsx";
import { QueryClient } from "@tanstack/react-query";
import { routeTree } from "./routeTree.gen";

// import { useQueryClient } from "@tanstack/react-query";

const queryClient = new QueryClient();
// const queryClient = useQueryClient();

const router = createRouter({
  routeTree,
  context: {
    queryClient, // Передаем клиент во все loader'ы приложения
  },
  scrollRestoration: true, // Включает автоматическое управление прокруткой
  // context: { auth },
  defaultNotFoundComponent: () => {
    return <Error404notFound />;
  },

  defaultPendingMs: 500, // Set the default pending time to 500ms (0,5 seconds)
  // other options can be added here. Default is 1 sec.
  defaultPendingMinMs: 2000,
  // that ensures a pending component is displayed for at least a certain amount
  // of time, even if the data loads quickly
});

function App() {
  return <RouterProvider router={router} />;
}

export default App;
