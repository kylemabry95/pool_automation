import React from "react";

type ChlorineStatus = {
  level: number | null;
  units: string;
  sensorStatus: "active" | "disconnected" | "invalid" | "stale" | "unknown";
  readingQuality: "valid" | "invalid" | "stale" | "missing";
  measuredAtUtc: string | null;
};

type PoolDetailProps = {
  poolId?: string;
  pool?: {
    poolId: string;
    name: string;
    chlorineLevel?: number;
    chlorineUnits?: string;
    sensorStatus?: ChlorineStatus["sensorStatus"];
    readingQuality?: ChlorineStatus["readingQuality"];
    measuredAtUtc?: string;
  };
  alerts?: Array<{ alertId: string; severity: string; message: string }>;
};

export function PoolDetail({ poolId, pool, alerts = [] }: PoolDetailProps) {
  const effectivePoolId = pool?.poolId || poolId || "unknown";
  const chlorineLevel = pool?.chlorineLevel;
  const chlorineUnits = pool?.chlorineUnits || "ppm";
  const sensorStatus = pool?.sensorStatus || "unknown";
  const readingQuality = pool?.readingQuality || "missing";

  const isChlorineAvailable =
    sensorStatus === "active" && readingQuality === "valid";

  const getQualityClassName = () => {
    switch (readingQuality) {
      case "valid":
        return "quality-valid";
      case "stale":
        return "quality-stale";
      case "invalid":
        return "quality-invalid";
      case "missing":
        return "quality-missing";
      default:
        return "quality-unknown";
    }
  };

  return (
    <section>
      <h2>Pool Detail: {effectivePoolId}</h2>
      {pool?.name && <p>Name: {pool.name}</p>}

      <div className="pool-status-section">
        <h3>Water Quality</h3>

        {/* Chlorine Level Display */}
        <div className="status-item chlorine-status">
          <label>Chlorine</label>
          {isChlorineAvailable ? (
            <div className="chlorine-display">
              <span className="chlorine-value">{chlorineLevel}</span>
              <span className="chlorine-units">{chlorineUnits}</span>
              <span
                className={`chlorine-quality-indicator ${getQualityClassName()}`}
                data-testid="chlorine-quality-indicator"
              >
                {readingQuality}
              </span>
            </div>
          ) : (
            <div className="chlorine-unavailable">
              <span className="unavailable-text">Unavailable</span>
              <span className="sensor-status-badge">{sensorStatus}</span>
            </div>
          )}

          {/* Safety Indicators */}
          {readingQuality === "stale" && (
            <div
              className="alert alert-warning"
              data-testid="chlorine-stale-warning"
              role="alert"
            >
              ⚠️ Chlorine reading is stale. Sensor may have stopped reporting.
            </div>
          )}

          {readingQuality === "invalid" && (
            <div
              className="alert alert-critical"
              data-testid="chlorine-invalid-alert"
              role="alert"
            >
              ⚠️ Chlorine reading is invalid. Manual intervention required.
            </div>
          )}

          {readingQuality === "missing" && (
            <div
              className="alert alert-critical"
              data-testid="chlorine-missing-alert"
              role="alert"
            >
              ⚠️ No chlorine reading available. Check sensor connection.
            </div>
          )}

          {!isChlorineAvailable && (
            <button
              className="btn-override disabled"
              data-testid="chlorine-override-button"
              disabled
              title="Manual override unavailable until sensor is valid"
            >
              Manual Override (Disabled)
            </button>
          )}

          {isChlorineAvailable && (
            <button
              className="btn-override"
              data-testid="chlorine-override-button"
              title="Activate pump immediately (bypasses threshold)"
            >
              Manual Activate Pump
            </button>
          )}
        </div>

        {/* Sensor Status Info */}
        <details className="sensor-details">
          <summary>Sensor Details</summary>
          <dl>
            <dt>Status</dt>
            <dd>{sensorStatus}</dd>
            <dt>Last Reading</dt>
            <dd>
              {pool?.measuredAtUtc
                ? new Date(pool.measuredAtUtc).toLocaleString()
                : "Never"}
            </dd>
            <dt>Quality</dt>
            <dd className={getQualityClassName()}>{readingQuality}</dd>
          </dl>
        </details>
      </div>

      {/* Alerts Section */}
      {alerts.length > 0 && (
        <div className="alerts-section">
          <h3>Alerts</h3>
          <ul>
            {alerts.map((alert) => (
              <li key={alert.alertId}>
                [{alert.severity}] {alert.message}
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}

export default PoolDetail;
