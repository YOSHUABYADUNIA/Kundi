import { createFileRoute } from "@tanstack/react-router";
import { useEffect } from "react";

import { getToken } from "../lib/session";

/** Entry point: a signed-in member goes to their organizations, anyone else to the login. */
const Home = () => {
  const navigate = Route.useNavigate();

  useEffect(() => {
    void navigate({ to: getToken() ? "/orgs" : "/login", replace: true });
  }, [navigate]);

  return <main className="min-h-full" />;
};

export const Route = createFileRoute("/")({
  component: Home,
  // The choice depends on the browser's local session, not on the server.
  ssr: false,
});
