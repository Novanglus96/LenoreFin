import { computed, watchEffect } from "vue";
import { useQuery } from "@tanstack/vue-query";
import apiClient from "./apiClient";

const DEFAULT_TITLE = "LenoreFin";

async function getInstance() {
  const response = await apiClient.get("/administration/instance/");
  return response.data;
}

/**
 * Which LenoreFin deployment this is, from INSTANCE_NAME / INSTANCE_COLOR on
 * the backend. Public endpoint, so it works on the login page. A blank name
 * means "not configured" and every indicator stays hidden.
 */
export function useInstance() {
  const { data } = useQuery({
    queryKey: ["instance"],
    queryFn: getInstance,
    staleTime: Infinity,
    retry: 1,
  });

  const instanceName = computed(() => data.value?.name || "");
  const instanceColor = computed(() => data.value?.color || "primary");
  const hasInstance = computed(() => instanceName.value !== "");

  return { instanceName, instanceColor, hasInstance };
}

/** Keep the browser tab title in step with the instance name. */
export function useInstanceTitle() {
  const { instanceName } = useInstance();
  watchEffect(() => {
    document.title = instanceName.value
      ? `${instanceName.value} · ${DEFAULT_TITLE}`
      : DEFAULT_TITLE;
  });
}
