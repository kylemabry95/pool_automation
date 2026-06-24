import React from "react";

type PoolSummary = {
  poolId: string;
  name: string;
  timezone: string;
  online: boolean;
};

export function FleetOverview({ pools }: { pools: PoolSummary[] }) {
  return (
    <main>
      <h1>Fleet Overview</h1>
      <ul>
        {pools.map((pool) => (
          <li key={pool.poolId}>
            <strong>{pool.name}</strong> ({pool.poolId}) - {pool.online ? "online" : "offline"}
          </li>
        ))}
      </ul>
    </main>
  );
}

export default FleetOverview;
