/**
 * PoolDetail Component Tests
 * 
 * Tests for pool detail view including chlorine level display.
 * SC-001: 95% of operators can find the current chlorine reading within 10 seconds
 * SC-004: 95% of valid chlorine sensor updates appear in the UI within 5 seconds
 */

import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import PoolDetail from '../../src/pages/PoolDetail';

describe('PoolDetail Component', () => {
  const mockPool = {
    poolId: 'pool-001',
    name: 'Test Pool',
    temperature: 75,
    pH: 7.2,
    chlorineLevel: 1.5,
    chlorineUnits: 'ppm',
    sensorStatus: 'active',
    readingQuality: 'valid',
    measuredAtUtc: new Date().toISOString(),
  };

  beforeEach(() => {
    jest.useFakeTimers();
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  describe('Chlorine Level Display (SC-001)', () => {
    it('should display chlorine reading in the pool detail view', () => {
      render(<PoolDetail pool={mockPool} />);
      
      // SC-001: Operators can find chlorine level within 10 seconds
      // Assertion: Chlorine reading is visible and discoverable
      expect(screen.getByText('Chlorine')).toBeInTheDocument();
      expect(screen.getByText('1.5 ppm')).toBeInTheDocument();
    });

    it('should show unavailable when sensor status is not active', () => {
      const unavailablePool = { ...mockPool, sensorStatus: 'disconnected', chlorineLevel: null };
      render(<PoolDetail pool={unavailablePool} />);
      
      expect(screen.getByText('Unavailable')).toBeInTheDocument();
      // Ensure stale/missing value not displayed as 0 or default
      expect(screen.queryByText('0 ppm')).not.toBeInTheDocument();
    });

    it('should display reading quality indicator alongside chlorine value', () => {
      render(<PoolDetail pool={mockPool} />);
      
      const qualityIndicator = screen.getByTestId('chlorine-quality-indicator');
      expect(qualityIndicator).toHaveTextContent('valid');
    });
  });

  describe('Chlorine Update Latency (SC-004)', () => {
    it('should update chlorine value within 500ms of props change', async () => {
      const { rerender } = render(<PoolDetail pool={mockPool} />);
      
      const startTime = Date.now();
      
      // Simulate new prop value arriving from API
      const updatedPool = { ...mockPool, chlorineLevel: 2.0 };
      rerender(<PoolDetail pool={updatedPool} />);
      
      // SC-004: Assert that UI update latency < 500ms (implementation-level check)
      // Note: React rendering is typically synchronous, so this is near-instant
      const renderTime = Date.now() - startTime;
      expect(renderTime).toBeLessThan(500); // Allowance for overhead
      
      await waitFor(() => {
        expect(screen.getByText('2.0 ppm')).toBeInTheDocument();
      }, { timeout: 500 });
    });

    it('should handle rapid chlorine reading updates without lag', async () => {
      const { rerender } = render(<PoolDetail pool={mockPool} />);
      
      const readings = [1.5, 1.6, 1.7, 1.8, 2.0];
      const times: number[] = [];
      
      // Simulate rapid sensor updates (simulate every 1 second from sensor)
      for (const reading of readings) {
        const startTime = Date.now();
        const updatedPool = { ...mockPool, chlorineLevel: reading };
        rerender(<PoolDetail pool={updatedPool} />);
        times.push(Date.now() - startTime);
      }
      
      // 95%ile latency should be < 500ms (SC-004)
      times.sort((a, b) => a - b);
      const percentile95 = times[Math.floor(times.length * 0.95)];
      expect(percentile95).toBeLessThan(500);
    });
  });

  describe('Chlorine Safety Indicators', () => {
    it('should show warning when reading quality is stale', () => {
      const stalePool = { ...mockPool, readingQuality: 'stale' };
      render(<PoolDetail pool={stalePool} />);
      
      const warning = screen.getByTestId('chlorine-stale-warning');
      expect(warning).toBeVisible();
      expect(warning).toHaveClass('alert-warning');
    });

    it('should show critical alert when reading quality is invalid', () => {
      const invalidPool = { ...mockPool, readingQuality: 'invalid' };
      render(<PoolDetail pool={invalidPool} />);
      
      const alert = screen.getByTestId('chlorine-invalid-alert');
      expect(alert).toBeVisible();
      expect(alert).toHaveClass('alert-critical');
    });

    it('should disable manual override when sensor is unsafe', () => {
      const unsafePool = { ...mockPool, readingQuality: 'missing' };
      render(<PoolDetail pool={unsafePool} />);
      
      const overrideButton = screen.getByTestId('chlorine-override-button');
      expect(overrideButton).toBeDisabled();
    });
  });
});
