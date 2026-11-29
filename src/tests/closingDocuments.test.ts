/**
 * Tests for closingDocuments utility functions.
 */

import { describe, it, expect } from 'vitest';
import {
  CLOSING_DOC_KIND_LABELS,
  INVOICE_STATUS_META,
  DEFAULT_STATUS_NOTIFICATION_SETTINGS,
} from '../utils/closingDocuments';
import type { ClosingDocKind, InvoiceStatus } from '../types';

describe('CLOSING_DOC_KIND_LABELS', () => {
  it('should have labels for all closing doc kinds', () => {
    expect(CLOSING_DOC_KIND_LABELS.act_services).toBe('Акт оказанных услуг');
    expect(CLOSING_DOC_KIND_LABELS.ks2).toBe('Акт КС-2 (ОКУД 0322005)');
    expect(CLOSING_DOC_KIND_LABELS.ks3).toBe('Справка КС-3 (ОКУД 0322001)');
    expect(CLOSING_DOC_KIND_LABELS.invoice).toBe('Счёт на оплату услуг');
  });

  it('should have exactly 4 entries', () => {
    const keys = Object.keys(CLOSING_DOC_KIND_LABELS) as ClosingDocKind[];
    expect(keys).toHaveLength(4);
  });
});

describe('INVOICE_STATUS_META', () => {
  it('should have meta for all invoice statuses', () => {
    const statuses: InvoiceStatus[] = [
      'not_issued',
      'issued',
      'partially_paid',
      'paid',
      'overdue',
    ];

    for (const status of statuses) {
      expect(INVOICE_STATUS_META[status]).toBeDefined();
      expect(INVOICE_STATUS_META[status].label).toBeTruthy();
      expect(INVOICE_STATUS_META[status].shortLabel).toBeTruthy();
      expect(INVOICE_STATUS_META[status].badgeClass).toBeTruthy();
    }
  });

  it('should have exactly 5 entries', () => {
    const keys = Object.keys(INVOICE_STATUS_META) as InvoiceStatus[];
    expect(keys).toHaveLength(5);
  });

  it('should have correct labels for each status', () => {
    expect(INVOICE_STATUS_META.not_issued.label).toBe('Счёт не выставлен');
    expect(INVOICE_STATUS_META.issued.label).toBe('Счёт выставлен');
    expect(INVOICE_STATUS_META.paid.label).toBe('Оплачен полностью');
    expect(INVOICE_STATUS_META.overdue.label).toBe('Просрочен');
  });
});

describe('DEFAULT_STATUS_NOTIFICATION_SETTINGS', () => {
  it('should have all required fields', () => {
    const settings = DEFAULT_STATUS_NOTIFICATION_SETTINGS;
    expect(settings.enabled).toBe(true);
    expect(settings.onVolumeCloseActKs2).toBe(true);
    expect(settings.onActSignedChange).toBe(true);
    expect(settings.onInvoiceIssued).toBe(true);
    expect(settings.onInvoiceStatusChange).toBe(true);
    expect(settings.sendToBranchChat).toBe(true);
    expect(settings.sendToMaxClientBot).toBe(false);
    expect(settings.remindDebtOverdueDays).toBe(5);
  });
});
