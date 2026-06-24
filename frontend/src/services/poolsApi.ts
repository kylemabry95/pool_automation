export type HostedCommandRequest = {
  componentId?: string;
  commandType: string;
  parameters?: Record<string, unknown>;
};

export async function fetchFleetOverview(baseUrl: string) {
  const response = await fetch(`${baseUrl}/v1/pools`);
  if (!response.ok) throw new Error("failed to load pools");
  return response.json();
}

export async function fetchPoolStatus(baseUrl: string, poolId: string) {
  const response = await fetch(`${baseUrl}/v1/pools/${poolId}/status`);
  if (!response.ok) throw new Error("failed to load pool status");
  return response.json();
}

export async function submitHostedCommand(baseUrl: string, poolId: string, request: HostedCommandRequest) {
  const response = await fetch(`${baseUrl}/v1/pools/${poolId}/commands`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  return response.json();
}
