import React from "react";

type PoolDetailProps = {
  poolId: string;
  alerts: Array<{ alertId: string; severity: string; message: string }>;
};

export function PoolDetail({ poolId, alerts }: PoolDetailProps) {
  return (
    <section>
      <h2>Pool Detail: {poolId}</h2>
      <h3>Alerts</h3>
      <ul>
        {alerts.map((alert) => (
          <li key={alert.alertId}>
            [{alert.severity}] {alert.message}
          </li>
        ))}
      </ul>
    </section>
  );
}

export default PoolDetail;
