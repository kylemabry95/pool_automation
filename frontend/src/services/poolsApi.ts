export type HostedCommandRequest = {
  componentId?: string;
  commandType: string;
  parameters?: Record<string, unknown>;
};

export type ChlorineStatus = {
  level: number | null;
  units: string;
  sensorStatus: "active" | "disconnected" | "invalid" | "stale" | "unknown";
  readingQuality: "valid" | "invalid" | "stale" | "missing";
  measuredAtUtc: string | null;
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

/**
 * Fetch the chlorine reading for a pool from the pool status endpoint.
 * 
 * @param baseUrl - The API base URL
 * @param poolId - The pool identifier
 * @returns Promise resolving to chlorine status, or null if not configured
 */
export async function fetchChlorineReading(
  baseUrl: string,
  poolId: string
): Promise<ChlorineStatus | null> {
  try {
    const status = await fetchPoolStatus(baseUrl, poolId);
    return status.chlorine || null;
  } catch (error) {
    console.error(`Failed to fetch chlorine reading for pool ${poolId}:`, error);
    return null;
  }
}

/**
 * Update the chlorine threshold for a pool.
 * 
 * @param baseUrl - The API base URL
 * @param poolId - The pool identifier
 * @param thresholdValue - The new threshold level in pool units
 * @param automaticDosingEnabled - Whether automatic dosing is enabled
 * @returns Promise resolving to the updated threshold state
 */
export async function updateChlorineThreshold(
  baseUrl: string,
  poolId: string,
  thresholdValue: number,
  automaticDosingEnabled: boolean
): Promise<Record<string, unknown>> {
  const response = await fetch(
    `${baseUrl}/v1/pools/${poolId}/chlorine-threshold`,
    {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        thresholdValue,
        automaticDosingEnabled,
      }),
    }
  );

  if (!response.ok) {
    throw new Error(
      `Failed to update chlorine threshold: ${response.status} ${response.statusText}`
    );
  }

  return response.json();
}

/**
 * Activate the chlorine pump manually (operator override).
 * 
 * @param baseUrl - The API base URL
 * @param poolId - The pool identifier
 * @returns Promise resolving when pump activation completes
 */
export async function manuallyActivateChlorinePump(
  baseUrl: string,
  poolId: string
): Promise<Record<string, unknown>> {
  const response = await fetch(
    `${baseUrl}/v1/pools/${poolId}/chlorine-pump-override`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        action: "activate",
      }),
    }
  );

  if (!response.ok) {
    throw new Error(
      `Failed to activate chlorine pump: ${response.status} ${response.statusText}`
    );
  }

  return response.json();
}

/**
 * Check if a chlorine reading is safe for dosing decisions.
 * 
 * @param chlorine - The chlorine status to check
 * @returns true if the reading is safe for dosing, false otherwise
 */
export function isChlorineSafeForDosing(chlorine: ChlorineStatus): boolean {
  return (
    chlorine.sensorStatus === "active" &&
    chlorine.readingQuality === "valid"
  );
}

/**
 * Format a chlorine reading for display.
 * 
 * @param level - The chlorine level value
 * @param units - The units for display
 * @returns Formatted string, e.g. "1.5 ppm"
 */
export function formatChlorineLevel(
  level: number | null,
  units: string
): string {
  if (level === null) {
    return "Unavailable";
  }
  return `${level.toFixed(2)} ${units}`;
}
