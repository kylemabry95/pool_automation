"""
React component for manual chlorine pump override modal.

Allows operators to manually activate the chlorine pump with time-based duration,
subject to safety policy constraints (stale/invalid readings block activation).
"""

import React, { useState } from 'react';

export interface ChlorineOverrideModalProps {
  poolId: string;
  isOpen: boolean;
  onClose: () => void;
  onOverride: (durationSeconds: number, notes?: string) => Promise<void>;
  currentReadingQuality: 'valid' | 'invalid' | 'stale' | 'missing';
  sensorStatus: 'active' | 'disconnected' | 'invalid' | 'stale' | 'unknown';
  currentChlorineLevel: number | null;
  threshold: number;
}

/**
 * ChlorineOverrideModal renders a modal dialog for manual pump activation.
 * 
 * Safety Features:
 * - Disables override button if sensor reading is not safe (not 'valid' AND 'active')
 * - Shows visual warnings about reading quality
 * - Limits duration to 1 hour maximum
 * - Requires operator confirmation with notes tracking
 */
export const ChlorineOverrideModal: React.FC<ChlorineOverrideModalProps> = ({
  poolId,
  isOpen,
  onClose,
  onOverride,
  currentReadingQuality,
  sensorStatus,
  currentChlorineLevel,
  threshold,
}) => {
  const [durationSeconds, setDurationSeconds] = useState(300); // Default 5 minutes
  const [notes, setNotes] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const isSafeForOverride =
    currentReadingQuality === 'valid' && sensorStatus === 'active';

  const durationMinutes = Math.floor(durationSeconds / 60);
  const durationSeconds_remainder = durationSeconds % 60;

  const handleOverride = async () => {
    setIsLoading(true);
    setError(null);
    try {
      await onOverride(durationSeconds, notes);
      setDurationSeconds(300);
      setNotes('');
      onClose();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Failed to activate override'
      );
    } finally {
      setIsLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: 'rgba(0, 0, 0, 0.5)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 1000,
      }}
      onClick={onClose}
    >
      <div
        style={{
          backgroundColor: 'white',
          borderRadius: '8px',
          padding: '24px',
          maxWidth: '500px',
          width: '90%',
          boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <h2 style={{ margin: '0 0 16px 0', color: '#333' }}>
          Manual Chlorine Pump Override
        </h2>

        {/* Current Status Section */}
        <div
          style={{
            backgroundColor: '#f5f5f5',
            padding: '12px',
            borderRadius: '4px',
            marginBottom: '16px',
            fontSize: '14px',
          }}
        >
          <div style={{ marginBottom: '8px' }}>
            <strong>Current Level:</strong>{' '}
            {currentChlorineLevel !== null
              ? `${currentChlorineLevel.toFixed(2)} ppm`
              : 'Unavailable'}
          </div>
          <div style={{ marginBottom: '8px' }}>
            <strong>Threshold:</strong> {threshold} ppm
          </div>
          <div style={{ marginBottom: '8px' }}>
            <strong>Reading Quality:</strong>{' '}
            <span
              style={{
                display: 'inline-block',
                padding: '2px 8px',
                borderRadius: '4px',
                backgroundColor:
                  currentReadingQuality === 'valid'
                    ? '#d4edda'
                    : currentReadingQuality === 'stale'
                      ? '#fff3cd'
                      : '#f8d7da',
                color:
                  currentReadingQuality === 'valid'
                    ? '#155724'
                    : currentReadingQuality === 'stale'
                      ? '#856404'
                      : '#721c24',
                fontSize: '12px',
              }}
            >
              {currentReadingQuality}
            </span>
          </div>
          <div>
            <strong>Sensor Status:</strong>{' '}
            <span
              style={{
                display: 'inline-block',
                padding: '2px 8px',
                borderRadius: '4px',
                backgroundColor:
                  sensorStatus === 'active' ? '#d4edda' : '#f8d7da',
                color: sensorStatus === 'active' ? '#155724' : '#721c24',
                fontSize: '12px',
              }}
            >
              {sensorStatus}
            </span>
          </div>
        </div>

        {/* Safety Warnings */}
        {!isSafeForOverride && (
          <div
            style={{
              backgroundColor: '#f8d7da',
              borderLeft: '4px solid #dc3545',
              padding: '12px',
              marginBottom: '16px',
              borderRadius: '4px',
              color: '#721c24',
              fontSize: '14px',
            }}
          >
            <strong>⚠️ Safety Warning:</strong> Sensor reading is not safe for
            dosing. Override is blocked until a fresh, valid reading is
            available. Please check sensor connectivity and try again.
          </div>
        )}

        {/* Duration Selector */}
        <div style={{ marginBottom: '16px' }}>
          <label
            htmlFor="duration-input"
            style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}
          >
            Pump Duration
          </label>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <input
              id="duration-input"
              type="range"
              min="60"
              max="3600"
              step="60"
              value={durationSeconds}
              onChange={(e) => setDurationSeconds(parseInt(e.target.value))}
              disabled={!isSafeForOverride || isLoading}
              style={{ flex: 1 }}
            />
            <div
              style={{
                minWidth: '80px',
                backgroundColor: '#f5f5f5',
                padding: '8px',
                borderRadius: '4px',
                textAlign: 'center',
                fontSize: '14px',
                fontWeight: 'bold',
              }}
            >
              {durationMinutes}m {durationSeconds_remainder}s
            </div>
          </div>
          <div style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>
            Max: 1 hour (3600 seconds)
          </div>
        </div>

        {/* Operator Notes */}
        <div style={{ marginBottom: '16px' }}>
          <label
            htmlFor="notes-input"
            style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}
          >
            Operator Notes (Optional)
          </label>
          <textarea
            id="notes-input"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            disabled={!isSafeForOverride || isLoading}
            placeholder="e.g., 'Dosing before party', 'Sensor maintenance expected in 2h'"
            style={{
              width: '100%',
              minHeight: '80px',
              padding: '8px',
              border: '1px solid #ddd',
              borderRadius: '4px',
              fontFamily: 'inherit',
              fontSize: '14px',
              opacity: !isSafeForOverride || isLoading ? 0.6 : 1,
              cursor:
                !isSafeForOverride || isLoading ? 'not-allowed' : 'inherit',
            }}
          />
        </div>

        {/* Error Message */}
        {error && (
          <div
            style={{
              backgroundColor: '#f8d7da',
              color: '#721c24',
              padding: '12px',
              borderRadius: '4px',
              marginBottom: '16px',
              fontSize: '14px',
            }}
          >
            <strong>Error:</strong> {error}
          </div>
        )}

        {/* Action Buttons */}
        <div style={{ display: 'flex', gap: '8px', justifyContent: 'flex-end' }}>
          <button
            onClick={onClose}
            disabled={isLoading}
            style={{
              padding: '8px 16px',
              border: '1px solid #ddd',
              borderRadius: '4px',
              backgroundColor: '#f5f5f5',
              cursor: isLoading ? 'not-allowed' : 'pointer',
              opacity: isLoading ? 0.6 : 1,
            }}
          >
            Cancel
          </button>
          <button
            onClick={handleOverride}
            disabled={!isSafeForOverride || isLoading}
            style={{
              padding: '8px 16px',
              border: 'none',
              borderRadius: '4px',
              backgroundColor: isSafeForOverride && !isLoading ? '#dc3545' : '#ccc',
              color: 'white',
              cursor:
                isSafeForOverride && !isLoading ? 'pointer' : 'not-allowed',
              fontWeight: 'bold',
            }}
          >
            {isLoading ? 'Activating...' : 'Activate Override'}
          </button>
        </div>

        {/* Safety Disclaimer */}
        <div
          style={{
            marginTop: '16px',
            padding: '12px',
            backgroundColor: '#e2e3e5',
            borderRadius: '4px',
            fontSize: '12px',
            color: '#383d41',
          }}
        >
          <strong>⚡ Important:</strong> Manual override bypasses automatic
          threshold rules but respects safety policy. The pump will not activate
          if the sensor reading is stale, invalid, or missing. All override
          activations are logged for audit purposes.
        </div>
      </div>
    </div>
  );
};

export default ChlorineOverrideModal;
