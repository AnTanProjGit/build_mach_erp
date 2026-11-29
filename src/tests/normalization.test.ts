/**
 * Tests for data normalization functions used in App.tsx.
 */

import { describe, it, expect } from 'vitest';

// We can't easily import App.tsx due to React dependencies,
// so we test the normalization logic inline.

describe('Data normalization logic', () => {
  describe('normalizeEquipment', () => {
    const normalizeEquipment = (eq: any) => ({
      ...eq,
      purchasePrice: Number(eq.purchasePrice) || 0,
      currentValue: Number(eq.currentValue) || 0,
      hourlyRate: Number(eq.hourlyRate) || 0,
      fuelRateHour: Number(eq.fuelRateHour) || 0,
      currentHours: Number(eq.currentHours) || 0,
      monthHours: Number(eq.monthHours) || 0,
      mileageKmMonth: Number(eq.mileageKmMonth) || 0,
      revenueMonth: Number(eq.revenueMonth) || 0,
      fuelCostMonth: Number(eq.fuelCostMonth) || 0,
      driverSalaryMonth: Number(eq.driverSalaryMonth) || 0,
      repairCostMonth: Number(eq.repairCostMonth) || 0,
      transportCostMonth: Number(eq.transportCostMonth) || 0,
      subcontractCostMonth: Number(eq.subcontractCostMonth) || 0,
      overheadsAllocated: Number(eq.overheadsAllocated) || 0,
      downtimeHoursMonth: Number(eq.downtimeHoursMonth) || 0,
      nextMaintenanceInHours: Number(eq.nextMaintenanceInHours) || 0,
    });

    it('should convert string numbers to actual numbers', () => {
      const input = {
        id: 'eq-1',
        name: 'Excavator',
        purchasePrice: '5000000',
        hourlyRate: '3500',
        fuelRateHour: '45',
      };
      const result = normalizeEquipment(input);
      expect(result.purchasePrice).toBe(5000000);
      expect(result.hourlyRate).toBe(3500);
      expect(result.fuelRateHour).toBe(45);
      expect(typeof result.purchasePrice).toBe('number');
    });

    it('should default missing numeric fields to 0', () => {
      const input = { id: 'eq-1', name: 'Excavator' };
      const result = normalizeEquipment(input);
      expect(result.purchasePrice).toBe(0);
      expect(result.currentValue).toBe(0);
      expect(result.monthHours).toBe(0);
    });

    it('should preserve non-numeric fields', () => {
      const input = { id: 'eq-1', name: 'Test Excavator', type: 'excavator' };
      const result = normalizeEquipment(input);
      expect(result.id).toBe('eq-1');
      expect(result.name).toBe('Test Excavator');
      expect(result.type).toBe('excavator');
    });
  });

  describe('normalizeDeal', () => {
    const normalizeDeal = (d: any) => ({
      ...d,
      hoursRequested: Number(d.hoursRequested) || 0,
      shiftsRequested: Number(d.shiftsRequested) || 0,
      hourlyRateAgreed: Number(d.hourlyRateAgreed) || 0,
      estimatedAmount: Number(d.estimatedAmount) || 0,
      debtAmount: Number(d.debtAmount) || 0,
      paidAmount: Number(d.paidAmount) || 0,
    });

    it('should convert string numbers to actual numbers', () => {
      const input = {
        id: 'deal-1',
        clientName: 'Test Client',
        estimatedAmount: '1000000',
        debtAmount: '200000',
      };
      const result = normalizeDeal(input);
      expect(result.estimatedAmount).toBe(1000000);
      expect(result.debtAmount).toBe(200000);
    });

    it('should default missing numeric fields to 0', () => {
      const input = { id: 'deal-1', clientName: 'Test' };
      const result = normalizeDeal(input);
      expect(result.hoursRequested).toBe(0);
      expect(result.estimatedAmount).toBe(0);
    });
  });

  describe('normalizeOrder', () => {
    const normalizeOrder = (o: any) => ({
      ...o,
      plannedHours: Number(o.plannedHours) || 0,
      actualHours: Number(o.actualHours) || 0,
      hourlyRate: Number(o.hourlyRate) || 0,
      paidAmount: Number(o.paidAmount) || 0,
      totalAmount: Number(o.totalAmount) || 0,
    });

    it('should convert string numbers to actual numbers', () => {
      const input = {
        id: 'order-1',
        orderNumber: 'RO-001',
        totalAmount: '500000',
        plannedHours: '120',
      };
      const result = normalizeOrder(input);
      expect(result.totalAmount).toBe(500000);
      expect(result.plannedHours).toBe(120);
    });
  });

  describe('normalizeShift', () => {
    const normalizeShift = (s: any) => ({
      ...s,
      startHours: Number(s.startHours) || 0,
      endHours: Number(s.endHours) || 0,
      workHours: Number(s.workHours) || 0,
      downtimeHours: Number(s.downtimeHours) || 0,
      relocationHours: Number(s.relocationHours) || 0,
      mileageKm: Number(s.mileageKm) || 0,
      fuelLitersAdded: Number(s.fuelLitersAdded) || 0,
      fuelHourlyCalculated: Number(s.fuelHourlyCalculated) || 0,
      paymentAmountRub: Number(s.paymentAmountRub) || 0,
      subcontractCostRub: Number(s.subcontractCostRub) || 0,
      calculatedSalary: Number(s.calculatedSalary) || 0,
    });

    it('should convert string numbers to actual numbers', () => {
      const input = {
        id: 'shift-1',
        shiftNumber: 'SH-001',
        workHours: '8.5',
        fuelLitersAdded: '45',
      };
      const result = normalizeShift(input);
      expect(result.workHours).toBe(8.5);
      expect(result.fuelLitersAdded).toBe(45);
    });
  });
});
